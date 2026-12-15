
#!/usr/bin/env python3

import unittest
from io import StringIO
from contextlib import redirect_stdout

import scapy.all as scapy_all
from sniffer import TCPProcessor


class TestTCPProcessor(unittest.TestCase):

    def test_extract_ip_and_port(self):
        # Create a fake Scapy packet
        pkt = scapy_all.IP(src="1.1.1.1") / scapy_all.TCP(dport=80)

        # Capture the processor's output
        processor = TCPProcessor()

        output = StringIO()

        with redirect_stdout(output):
            processor.process(pkt)

        result = output.getvalue()

        # Verify the extracted IP and destination port
        self.assertIn("1.1.1.1", result)
        self.assertIn(":80", result)


if __name__ == "__main__":
    unittest.main()
