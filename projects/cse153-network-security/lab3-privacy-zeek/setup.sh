#!/bin/bash
# Lab 3 - Part 1: Zeek Traffic Analysis Setup and Traffic Generation
# Run this in the GitHub Codespace (Debian Bullseye devcontainer)
# Usage: chmod +x setup.sh && bash setup.sh
# NOTE: Uses sudo — do NOT run as "sudo bash setup.sh" (that breaks PATH)

set -e

echo "=== Lab 3: Zeek Traffic Analysis Setup ==="
echo ""

# -----------------------------------------------
# 1. Install Dependencies
# -----------------------------------------------
echo "[1/6] Installing system dependencies..."
# Remove broken yarn repo if present (bad GPG key in Codespaces)
sudo rm -f /etc/apt/sources.list.d/yarn.list 2>/dev/null || true
sudo apt-get update
sudo apt-get install -y build-essential cmake libpcap-dev libssl-dev zlib1g-dev \
    curl wget gnupg lsb-release \
    apache2 samba vsftpd \
    nmap hping3 ftp smbclient tcpdump dnsutils

# -----------------------------------------------
# 2. Install Zeek
# -----------------------------------------------
echo "[2/6] Installing Zeek..."

# The devcontainer is Debian Bullseye (11)
# Try the Zeek APT repository
if ! command -v zeek &>/dev/null; then
    echo "deb http://download.opensuse.org/repositories/security:/zeek/Debian_11/ /" | sudo tee /etc/apt/sources.list.d/zeek.list
    curl -fsSL "https://download.opensuse.org/repositories/security:/zeek/Debian_11/Release.key" | gpg --dearmor | sudo tee /etc/apt/trusted.gpg.d/zeek.gpg > /dev/null
    sudo apt-get update
    sudo apt-get install -y zeek-lts || sudo apt-get install -y zeek || {
        echo ""
        echo "WARNING: Zeek package install failed."
        echo "Trying alternative: install via Zeek binary release..."
        # Fallback: build from source (slow but reliable)
        echo "Attempting source build as fallback..."
        cd /tmp
        wget -q "https://download.zeek.org/zeek-6.0.4.tar.gz" -O zeek.tar.gz || wget -q "https://download.zeek.org/zeek-5.0.0.tar.gz" -O zeek.tar.gz || {
            echo "ERROR: Could not download Zeek source. Install manually."
            echo "See ZeekLab.md for instructions."
        }
        if [ -f zeek.tar.gz ]; then
            tar xzf zeek.tar.gz
            cd zeek-*/
            mkdir -p build && cd build
            cmake .. -DCMAKE_INSTALL_PREFIX=/opt/zeek
            make -j$(nproc)
            sudo make install
        fi
        cd /workspaces/CSE153-Lab1/lab3
    }
fi

# Add Zeek to PATH for this session and future ones
if [ -d /opt/zeek/bin ]; then
    export PATH="/opt/zeek/bin:$PATH"
    echo 'export PATH="/opt/zeek/bin:$PATH"' | sudo tee /etc/profile.d/zeek.sh > /dev/null
fi

if command -v zeek &>/dev/null; then
    echo "Zeek installed successfully: $(zeek --version)"
else
    echo "WARNING: Zeek not in PATH. You may need to add /opt/zeek/bin to PATH manually."
    echo "Try: export PATH=/opt/zeek/bin:\$PATH"
fi

# -----------------------------------------------
# 3. Configure Services
# -----------------------------------------------
echo "[3/6] Configuring services..."

# Apache: start and create a test page
sudo service apache2 start || sudo systemctl start apache2 || true
echo "<html><body><h1>Lab 3 Test Server</h1><p>Test page for Zeek traffic analysis.</p></body></html>" | sudo tee /var/www/html/lab3test.html > /dev/null

# Samba: Create a shared directory
sudo mkdir -p /srv/samba/share
sudo chmod 777 /srv/samba/share
echo "This is a sensitive document - confidential data." | sudo tee /srv/samba/share/secret.txt > /dev/null
echo "Employee records file." | sudo tee /srv/samba/share/employees.txt > /dev/null

# Add Samba share config if not already present
if ! grep -q "\[labshare\]" /etc/samba/smb.conf 2>/dev/null; then
    sudo tee -a /etc/samba/smb.conf > /dev/null << 'SAMBACONF'

[labshare]
   path = /srv/samba/share
   browseable = yes
   read only = no
   guest ok = yes
   create mask = 0666
   directory mask = 0777
SAMBACONF
fi
sudo service smbd restart || sudo systemctl restart smbd || true

# vsftpd: Configure for local users
sudo sed -i 's/#write_enable=YES/write_enable=YES/' /etc/vsftpd.conf 2>/dev/null || true
sudo sed -i 's/write_enable=NO/write_enable=YES/' /etc/vsftpd.conf 2>/dev/null || true

# Create FTP test user
if ! id ftpuser &>/dev/null; then
    sudo useradd -m ftpuser
    echo "ftpuser:CHANGEME-lab-only" | sudo chpasswd
fi
echo "FTP test file content" | sudo tee /home/ftpuser/testfile.txt > /dev/null
sudo chown ftpuser:ftpuser /home/ftpuser/testfile.txt

sudo service vsftpd restart || sudo systemctl restart vsftpd || true

echo "Services configured: Apache (80), Samba (445), vsftpd (21)"

# -----------------------------------------------
# 4. Generate Traffic (with packet capture)
# -----------------------------------------------
echo "[4/6] Starting packet capture and generating traffic..."

CAPTURE_FILE="/tmp/lab3_capture.pcap"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ZEEK_OUTPUT_DIR="${SCRIPT_DIR}/zeek-logs"
mkdir -p "$ZEEK_OUTPUT_DIR"

# Start tcpdump capture in background
sudo tcpdump -i any -w "$CAPTURE_FILE" &
TCPDUMP_PID=$!
sleep 2  # Let tcpdump initialize

echo "  Generating HTTP traffic..."
curl -s http://localhost/ > /dev/null || true
curl -s http://localhost/lab3test.html > /dev/null || true
curl -s -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0" http://localhost/ > /dev/null || true
# External HTTP (generates DNS + HTTP)
curl -s http://example.com > /dev/null 2>&1 || true
curl -s http://neverssl.com > /dev/null 2>&1 || true

echo "  Generating FTP traffic..."
ftp -n localhost <<FTPEOF || true
user ftpuser CHANGEME-lab-only
ls
put /home/ftpuser/testfile.txt upload_test.txt
get testfile.txt /tmp/ftp_downloaded.txt
quit
FTPEOF

echo "  Generating Samba traffic..."
smbclient //localhost/labshare -N -c "ls; get secret.txt /tmp/smb_secret.txt" 2>/dev/null || true

echo "  Generating DNS traffic..."
dig example.com > /dev/null 2>&1 || true
dig google.com > /dev/null 2>&1 || true
dig yahoo.com > /dev/null 2>&1 || true
dig amazon.com > /dev/null 2>&1 || true
dig github.com > /dev/null 2>&1 || true
# Simulated queries to "suspicious" domains
dig malware-domain.com > /dev/null 2>&1 || true
dig tracking.badserver.net > /dev/null 2>&1 || true
dig c2-server.evil.com > /dev/null 2>&1 || true

echo "  Generating failed FTP logins (brute force simulation)..."
for i in $(seq 1 10); do
    ftp -n localhost <<FAILFTP 2>/dev/null || true
user ftpuser wrongpassword$i
quit
FAILFTP
done

echo "  Running port scan (for Zeek scan detection)..."
sudo nmap -sS -p 1-1000 localhost > /dev/null 2>&1 || true

echo "  Running SYN flood simulation (for Zeek DoS detection)..."
# Use timeout to prevent hping3 --flood from hanging (5 second burst is enough)
timeout 5 sudo hping3 -S --flood -p 80 localhost > /dev/null 2>&1 || true

sleep 3

# Stop capture
sudo kill $TCPDUMP_PID 2>/dev/null || true
wait $TCPDUMP_PID 2>/dev/null || true
echo "  Capture saved to $CAPTURE_FILE"
echo "  Capture size: $(du -h $CAPTURE_FILE | cut -f1)"

# -----------------------------------------------
# 5. Run Zeek Analysis
# -----------------------------------------------
echo "[5/6] Running Zeek analysis..."

cd "$ZEEK_OUTPUT_DIR"

if command -v zeek &>/dev/null; then
    echo "  Processing capture with default Zeek scripts..."
    zeek -r "$CAPTURE_FILE" 2>&1 || true
    echo ""
    echo "  Log files generated:"
    ls -la *.log 2>/dev/null || echo "  (no log files generated)"

    echo ""
    echo "  Processing capture with custom privacy_monitor.zeek..."
    if [ -f "${SCRIPT_DIR}/zeek-scripts/privacy_monitor.zeek" ]; then
        # Run in a subdirectory to avoid overwriting default logs
        mkdir -p custom_run && cd custom_run
        zeek -r "$CAPTURE_FILE" "${SCRIPT_DIR}/zeek-scripts/privacy_monitor.zeek" 2>&1 || true
        if [ -f notice.log ]; then
            echo "  Custom script notice entries:"
            cat notice.log
        fi
        # Copy custom notice.log back
        cp -f notice.log "$ZEEK_OUTPUT_DIR/privacy_notice.log" 2>/dev/null || true
        cd "$ZEEK_OUTPUT_DIR"
    fi
else
    echo "  WARNING: Zeek not found. Install Zeek and then run:"
    echo "  cd $ZEEK_OUTPUT_DIR && zeek -r $CAPTURE_FILE"
    echo "  cd $ZEEK_OUTPUT_DIR/custom_run && zeek -r $CAPTURE_FILE ${SCRIPT_DIR}/zeek-scripts/privacy_monitor.zeek"
fi

# -----------------------------------------------
# 6. Summary
# -----------------------------------------------
echo ""
echo "[6/6] Setup complete!"
echo ""
echo "=== Generated Files ==="
echo "Packet capture: $CAPTURE_FILE"
echo "Zeek logs directory: $ZEEK_OUTPUT_DIR"
echo ""
echo "=== Useful Zeek Commands ==="
echo "View HTTP log:    cat $ZEEK_OUTPUT_DIR/http.log | zeek-cut ts host uri method"
echo "View DNS log:     cat $ZEEK_OUTPUT_DIR/dns.log | zeek-cut ts query qtype_name answers"
echo "View FTP log:     cat $ZEEK_OUTPUT_DIR/ftp.log | zeek-cut ts user command arg reply_code"
echo "View connections: cat $ZEEK_OUTPUT_DIR/conn.log | zeek-cut ts id.orig_h id.resp_h id.resp_p proto service"
echo "View notices:     cat $ZEEK_OUTPUT_DIR/notice.log | zeek-cut ts note msg"
echo ""
echo "=== Next Steps ==="
echo "1. Review the generated log files in $ZEEK_OUTPUT_DIR"
echo "2. Use the log excerpts to fill in ZeekAnswers.md"
echo "3. Check privacy_notice.log for custom script detections"
