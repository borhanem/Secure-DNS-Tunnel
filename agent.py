from DNSModule import *

SRV_ADDR = "127.0.0.1"
XCHANGE_PORT = 8080
DNS_PORT = 53

if __name__ == '__main__':
    transfer = DNSTransferClient(SRV_ADDR, DNS_PORT, XCHANGE_PORT)
    transfer.main_loop()
