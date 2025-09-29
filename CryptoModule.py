from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.PublicKey import ECC
from Crypto.Hash import MD5, SHA256, SHAKE128
from Crypto.Protocol.DH import key_agreement

PADDING_BITS = 256
CHUNK_SIZE = 2048


class Helper(object):
    @staticmethod
    def kdf(x):
        return SHAKE128.new(x).read(32)


class JohnCrypto(object):
    def __init__(self):
        self.key = None
        self.iv = None
        self.aes_cipher = None
        self.sha256 = None

    def client_key_exchange(self, socket):
        my_key = ECC.generate(curve='p256')
        socket.send(my_key.public_key().export_key(format='raw'))
        peer_public_key = ECC.import_key(socket.recv(CHUNK_SIZE), curve_name='p256')
        session_key = key_agreement(static_priv=my_key, static_pub=peer_public_key, kdf=Helper.kdf)
        self.key = session_key

    def server_key_exchange(self, socket):
        my_key = ECC.generate(curve='p256')
        peer_public_key = ECC.import_key(socket.recv(CHUNK_SIZE), curve_name='p256')
        socket.send(my_key.public_key().export_key(format='raw'))
        session_key = key_agreement(static_priv=my_key, static_pub=peer_public_key, kdf=Helper.kdf)
        self.key = session_key

    def create_cipher(self):  # must call after key is set
        # set iv
        self.digest = MD5.new()
        self.digest.update(self.key)
        self.iv = self.digest.digest()

        # create cipher
        self.aes_cipher = AES.new(self.key, AES.MODE_CBC, self.iv)

    def hash(self, string):
        self.digest.update(string.encode())
        return self.digest.digest()

    def encrypt_str(self, str):  # return bytes
        return self.aes_cipher.encrypt(pad(str.encode(), PADDING_BITS))

    def decrypt_str(self, str):  # return bytes
        return unpad(self.aes_cipher.decrypt(str.encode()), PADDING_BITS)

    def decrypt_bytes(self, bytes):  # return bytes
        return unpad(self.aes_cipher.decrypt(bytes), PADDING_BITS)
