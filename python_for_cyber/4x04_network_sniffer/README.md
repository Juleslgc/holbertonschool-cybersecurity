
# Network Packet Sniffer

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Scapy](https://img.shields.io/badge/Scapy-Network%20Analysis-green)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

## Description

Network Packet Sniffer is a Python command-line tool built with Scapy.

It captures and analyzes network packets in real time. It supports:

- TCP, UDP, and ICMP packet inspection.
- Displaying source and destination IP addresses.
- Displaying TCP source and destination ports and flags.
- Filtering packets using BPF filters.
- Searching for specific strings in packet payloads.
- Saving captured packets to a PCAP file.
- Displaying hexadecimal packet data.
- Displaying packet statistics when capture stops.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/holbertonschool-cybersecurity.git
cd holbertonschool-cybersecurity/python_for_cyber/4x04_network_sniffer
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install scapy
```

### 4. Run the sniffer

Packet capture generally requires administrator privileges:

```bash
sudo .venv/bin/python sniffer.py
```

## Usage

The sniffer supports the following command-line options:

| Option | Description |
|---|---|
| `-i`, `--interface` | Network interface to capture packets from |
| `-f`, `--filter` | BPF filter expression |
| `--write` | Save captured packets to a PCAP file |
| `-v`, `--verbose` | Display hexadecimal packet data |
| `-s`, `--search` | Search for a string in packet payloads |
| `-h`, `--help` | Display help information |

### Examples

**Capture packets on a specific interface:**

```bash
sudo .venv/bin/python sniffer.py -i eth0
```

**Capture only TCP packets:**

```bash
sudo .venv/bin/python sniffer.py -i eth0 -f "tcp"
```

**Save captured packets to a PCAP file:**

```bash
sudo .venv/bin/python sniffer.py -i eth0 --write capture.pcap
```

**Display hexadecimal packet data:**

```bash
sudo .venv/bin/python sniffer.py -i eth0 -v
```

**Search for a string in packet payloads:**

```bash
sudo .venv/bin/python sniffer.py -i eth0 -s "password"
```

**Combine multiple options:**

```bash
sudo .venv/bin/python sniffer.py \
    -i eth0 \
    -f "tcp" \
    --write capture.pcap \
    -v \
    -s "admin"
```

### Displayed information

For TCP packets, the tool displays information such as:

```text
[TCP] 192.168.1.10:54321 -> 192.168.1.20:80 | Flags: S
```

When capture stops, packet statistics are displayed:

```text
--- Packet Statistics ---
100 TCP
50 UDP
10 ICMP
```

Press `Ctrl+C` to stop packet capture.

## Architecture

The sniffer uses a multithreaded architecture with a `Queue` to separate packet capture from packet processing.

### Thread 1: Capture Thread

- Uses Scapy's `sniff()` function to capture network packets.
- Sends captured packets to the queue using `put()`.
- Does not perform packet parsing or console printing.

### Queue: Packet Buffer

- Temporarily stores captured packets.
- Allows the capture thread to continue while packets are being processed.
- Uses FIFO (First In, First Out) ordering.

### Thread 2: Processing Thread

- Retrieves packets from the queue using `get()`.
- Analyzes TCP, UDP, and ICMP packets.
- Searches packet payloads when requested.
- Displays packet information and updates statistics.
- Writes packets to the PCAP file when enabled.

### Architecture overview

```text
       Network Interface
               |
               v
       +----------------+
       | Capture Thread |
       +----------------+
               |
               v
         packet_queue
               |
               v
      +-------------------+
      | Processing Thread |
      +-------------------+
               |
       +-------+-------+
       |       |       |
       v       v       v
      TCP     UDP     ICMP
       |
       v
  Console / PCAP / Statistics
```

This design prevents slow console output and packet analysis from directly blocking the capture callback.

**Note:** The queue is unbounded by default. If packet processing remains slower than capture, memory usage can increase.

## Testing

Run the unit tests with:

```bash
python -m unittest tests.py -v
```

Check code style with:

```bash
pycodestyle sniffer.py tests.py
```

Run static analysis with:

```bash
pylint sniffer.py
```

## Security Note

This tool is intended for educational purposes and authorized network monitoring.

Payload searches only work on data visible in plaintext. Encrypted traffic, such as HTTPS, cannot generally be searched for application-level strings without decryption.

Always obtain authorization before capturing network traffic.

## License

This project is intended for educational use.
