from CryptoModule import *
from scapy.all import *
from scapy.layers.all import *
from scapy.layers.inet import *
from scapy.layers.dns import *
import socket
import base64
import time
import textwrap

INTERFACE = 'lo'


class DNSTransferServer(object):
    def __init__(self, ip, dns_port, key_xchange_port):
        self.ip = ip
        self.dns_port = dns_port
        self.kx_port = key_xchange_port
        self.crypto = JohnCrypto
        self.perform_key_exchange()

        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.udp_socket.bind((self.ip, self.dns_port))
        # self.udp_socket.settimeout(1)

    def perform_key_exchange(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((self.ip, self.kx_port))
            sock.listen(5)
            print("Waiting for connections")

            conn, addr = sock.accept()
            print(f"Client Connected {addr}. Performing Key exchange")

            self.crypto.server_key_exchange(self.crypto, conn)
            print("Key exchange complete.")
            self.crypto.create_cipher(self.crypto)

    def parse_and_print(self, packet_list):
        whole_message = ''
        for packet in packet_list:
            data = packet[DNS][DNSQR].qname
            stripped = data.decode().split('.')[1]
            whole_message += stripped
        # TODO: dns query length problem encountered queries sent are too long so they get cut
        unbase = base64.b64decode(whole_message.encode())
        decrypted = self.crypto.decrypt_bytes(self.crypto, unbase).decode()
        if decrypted == "endl" or decrypted == "eof":
            print()
        else:
            print(decrypted, end=' ')

        return decrypted

    def send_dns_response(self, addr, response, id):
        dns_field = DNS(id=id, qd=DNSQR(qname="www.acknowledge.com"), an=DNSRR(rrname=response, rdata=self.ip))
        self.udp_socket.sendto(dns_field.__bytes__(), addr)

    def main_loop(self):
        print("\033[92m {}\033[00m".format("BEGIN SECURE CONNECTION"))
        seq = 0
        plain_msg = ''
        while plain_msg.lower() != "eof":
            packet_list = []
            for i in range(6):
                packet, addr = self.udp_socket.recvfrom(1024)
                self.send_dns_response(addr, str(seq), seq)
                packet_list.append(DNS(packet))
                seq += 1
            plain_msg = self.parse_and_print(packet_list)

        self.terminate()

    def terminate(self):
        print("\033[92m {}\033[00m".format("END SECURE CONNECTION"))
        self.udp_socket.close()


class DNSTransferClient(object):
    def __init__(self, server_ip, dns_port, key_exchange_port):
        self.server_ip = server_ip
        self.dns_port = dns_port
        self.packet_cache = []
        self.kx_port = key_exchange_port
        self.crypto = JohnCrypto
        self.perform_key_exchange()
        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp_socket.settimeout(2)

    def perform_key_exchange(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            while True:
                try:
                    sock.connect((self.server_ip, self.kx_port))
                    break
                except ConnectionRefusedError:
                    print("Connection to server refused, retrying in 5 seconds.")
                    time.sleep(5)

            print("Connection to server established.")

            self.crypto.client_key_exchange(self.crypto, sock)
            print("Key exchange complete.")
            self.crypto.create_cipher(self.crypto)

    def prepare_data(self, string):
        encrypted_bytes = self.crypto.encrypt_str(self.crypto, string)
        b64_string = base64.b64encode(encrypted_bytes)
        # encoded_seq_num = self.crypto.encrypt_str(self.crypto, str(seq_num))
        # b64_seq_num = base64.b64encode(encoded_seq_num)
        # TODO: add seq num to msg
        decoded_string = b64_string.decode()
        splitted = textwrap.wrap(decoded_string, width=63)
        queries = []
        for i in range(len(splitted)):
            queries.append(f"tunnel.{splitted[i]}.com".encode())
        # print(queries)
        return queries

    def rdt(self, message, seq):
        packet = DNS(id=int(seq), rd=1, qd=DNSQR(qname=message))
        # packet.show()
        self.packet_cache.append(packet.__bytes__())
        self.udp_socket.sendto(packet.__bytes__(), (self.server_ip, self.dns_port))
        while True:
            try:
                ans_bytes = self.udp_socket.recvfrom(1024)[0]
                ans_packet = DNS(ans_bytes)
                ack_num = ans_packet[DNS][DNSRR].rrname.decode().strip('.')
                if ack_num == str(seq):
                    break
                else:
                    print(f"Incorrect ACK")
                    self.udp_socket.sendto(self.packet_cache[int(ack_num)], (self.server_ip, self.dns_port))
            except socket.timeout:
                print(f"Timed out. Retransmitting last message.")
                self.udp_socket.sendto(packet.__bytes__(), (self.server_ip, self.dns_port))

    def main_loop(self):
        print("\033[92m {}\033[00m".format("BEGIN SECURE CONNECTION"))
        print("\033[95m {}\033[00m".format("INPUT \'EOF\' TO TERMINATE CONNECTION"))
        seq = 0
        inp = input("> ")
        while inp.lower() != "eof":
            inp_list = inp.split(" ")
            for string in inp_list:
                query_list = self.prepare_data(string)
                for query in query_list:
                    self.rdt(query, seq)
                    seq += 1
            endl_query_list = self.prepare_data("endl")
            for query in endl_query_list:
                self.rdt(query, seq)
                seq += 1
            inp = input("> ")

        self.terminate(seq)

    def terminate(self, seq):
        eof_query_list = self.prepare_data("eof")
        for query in eof_query_list:
            self.rdt(query, seq)
            seq += 1
        print("\033[92m {}\033[00m".format("END SECURE CONNECTION"))
        self.udp_socket.close()
