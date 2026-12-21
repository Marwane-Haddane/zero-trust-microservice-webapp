"""Create an offline, synthetic TCP capture. No packets are transmitted."""
import argparse
import ssl

from scapy.all import Ether, IP, TCP, Raw, wrpcap

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output")
args = parser.parse_args()
packets = []


def stream(source_port, destination_port, payload):
    client, server = "192.0.2.10", "192.0.2.20"

    def packet(src, dst, sport, dport, flags, seq, ack=0, data=b""):
        frame = Ether(src="02:00:00:00:00:10", dst="02:00:00:00:00:20")
        frame /= IP(src=src, dst=dst) / TCP(sport=sport, dport=dport, flags=flags, seq=seq, ack=ack)
        if data:
            frame /= Raw(data)
        packets.append(frame)

    packet(client, server, source_port, destination_port, "S", 100)
    packet(server, client, destination_port, source_port, "SA", 200, 101)
    packet(client, server, source_port, destination_port, "A", 101, 201)
    packet(client, server, source_port, destination_port, "PA", 101, 201, payload)
    packet(server, client, destination_port, source_port, "A", 201, 101 + len(payload))


outgoing = ssl.MemoryBIO()
client = ssl.create_default_context().wrap_bio(ssl.MemoryBIO(), outgoing, server_hostname="bank.lab.test")
try:
    client.do_handshake()
except ssl.SSLWantReadError:
    pass

stream(49152, 8443, outgoing.read())
stream(49153, 8080, b"GET / HTTP/1.1\r\nHost: bank.lab.test\r\n\r\n")
wrpcap(args.output, packets)
