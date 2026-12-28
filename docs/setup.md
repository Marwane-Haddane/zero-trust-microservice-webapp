# Lab setup

## Ubuntu

The application needs a running Docker daemon, Compose, and OpenSSL. Use the established Ubuntu terminal and its existing sudo workflow.

```bash
cd /path/to/your/clone
./scripts/setup-lab.sh
docker compose config --quiet
sudo docker compose up --build -d --wait
sudo docker compose ps -a
curl --cacert secrets/ca.crt --resolve bank.lab.test:8443:127.0.0.1 https://bank.lab.test:8443/
```

The setup script generates distinct local passwords, the JWT key pair, and the lab CA and server certificate. It skips regeneration when the initial setup is complete. Preserve the secrets directory alongside the database. Generating new files independently of an initialized database would break credentials. Passwords are in `secrets/alice.password`, `secrets/bob.password`, and `secrets/admin.password`. Read them privately and keep them out of screenshots, shell arguments, and reports.

`.env.example` documents supported overrides. Use the default loopback bind for the SSH tunnel. Keep the HTTPS port at 8443 so the browser origin and redirect match the deployment. The default HTTP redirect port is 8080.

## Windows access through the existing SSH forward

1. In a dedicated Windows test environment, add `127.0.0.1 bank.lab.test` to `C:\Windows\System32\drivers\etc\hosts` using an elevated editor. Leave the existing VirtualBox NAT rule scoped to Windows localhost. The prior setup recorded Windows `127.0.0.1:2222` forwarding to Ubuntu SSH on port 22.
2. From PowerShell, open the HTTPS and HTTP tunnels. Keep this window open.
   ```powershell
   ssh -o ExitOnForwardFailure=yes -p 2222 -N -L 127.0.0.1:8443:127.0.0.1:8443 -L 127.0.0.1:8080:127.0.0.1:8080 YOUR_VM_USER@127.0.0.1
   ```
3. Open **https://bank.lab.test:8443/** before trusting the CA. Capture the trust warning and close the tab. You can demonstrate the HTTP redirect at `http://bank.lab.test:8080/`.
4. Copy only the CA certificate and compare its fingerprint with Ubuntu.
   ```powershell
   scp -P 2222 YOUR_VM_USER@127.0.0.1:PATH_TO_CLONE/secrets/ca.crt .
   certutil -hashfile ca.crt SHA256
   ```
   Run `sha256sum secrets/ca.crt` in Ubuntu. Once the file hashes match, import the certificate through `certmgr.msc` under **Current User → Trusted Root Certification Authorities → Certificates**. Restart the test browser if it caches the warning. Browse to the same HTTPS URL, inspect the verified chain, and remove the lab CA from that store when the demonstration ends.

The URL worked with a local Nginx test on Ubuntu. The Windows tunnel and browser login require validation from Windows after Docker startup.

## Optional VirtualBox host-only path

Ubuntu currently shows `enp0s3` at `10.0.2.15/24` with default route through `10.0.2.2`. No host-only interface was observed. To support a Windows or Kali client without the SSH tunnel, power down the lab VM. In VirtualBox on Windows, open **Tools → Network → Host-only Networks** and create or select a host-only network. Keep **Adapter 1** as NAT. Under the Ubuntu VM's **Settings → Network → Adapter 2**, enable the adapter, choose **Host-only Adapter**, select that network and enable **Cable Connected**. Attach Kali to that same host-only network. Enable host-only DHCP or configure unused addresses in the configured subnet. Use `ip -br addr` and `ip route` in Ubuntu to identify its actual new address and interface.

For the optional direct path, set `BANK_BIND` to the verified Ubuntu host-only address in `.env`, apply Compose, and map `bank.lab.test` to that address on the dedicated lab clients. Keep NAT forwarding scoped to localhost and leave the bank and database free of inbound public forwards. The URL still uses the certificate hostname. Use the loopback SSH path by default. [VirtualBox networking guide](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/networkingdetails.html).

## Suricata

The offline fixture sends no network traffic. It needs Suricata and optional Scapy 2.7.0 in a Python environment. For live IDS, use Ubuntu's official Suricata package from the Ubuntu terminal after the bank runs.

```bash
sudo apt install suricata
mkdir -p /tmp/bank-ids-check
sudo suricata -T -c /etc/suricata/suricata.yaml -S "$PWD/security/suricata/lab.rules" -l /tmp/bank-ids-check
.venv/bin/python -m pip install scapy==2.7.0
.venv/bin/python security/suricata/make-fixture.py /tmp/bank-ids-check/bank.pcap
sudo suricata -r /tmp/bank-ids-check/bank.pcap -c /etc/suricata/suricata.yaml -S "$PWD/security/suricata/lab.rules" -l /tmp/bank-ids-check --runmode single
```

For live telemetry choose the interface by route and capture. For the SSH tunnel, Ubuntu's `enp0s3` carries encrypted SSH. Check `lo` for the forwarded connection to 8443 or the Compose edge bridge for the gateway leg. For direct access use the verified host-only interface. Confirm with a bounded capture such as `sudo tcpdump -ni <interface> -c 12 'tcp port 8443 or tcp port 8080'` while opening the bank. Create a dedicated log directory with `sudo install -d -m 0750 /var/log/suricata-bank`. Then run `sudo suricata -c /etc/suricata/suricata.yaml -S "$PWD/security/suricata/lab.rules" -i <interface> -l /var/log/suricata-bank` from the lab VM, keeping that process foreground for the demo. Look for the two lab signature IDs in `eve.json`. Keep app monitoring in the gateway and audit logs, since TLS encrypts HTTP payloads.

## Wazuh on a separate VM

The Wazuh Docker single-node installation calls for at least 4 cores, 8 GB RAM and 50 GB of storage. The quickstart's 90-day sizing is 120 GB for 1–25 agents. The bank VM has 3.3 GiB RAM and had 7.9 GiB of free disk at inspection. Use a separate manager VM that meets the requirements and keep it on the private lab network. [Wazuh Docker requirements](https://documentation.wazuh.com/current/deployment-options/docker/wazuh-container.html), [Wazuh quickstart](https://documentation.wazuh.com/current/quickstart.html).

Enroll an Ubuntu agent with the private manager using that version's documentation. Add the two `localfile` blocks from `security/wazuh/localfile.xml` inside the agent's existing `ossec_config`. Create a restricted `/var/log/zero-trust-bank` writable by a trusted collector and readable by the agent. From the project directory an authorized operator can pipe `sudo docker compose logs --tail 0 --follow --no-log-prefix authentication accounts payments gateway` through `python3 scripts/export-audit.py` into `audit.jsonl`. Run one collector, rotate the log, and store no request bodies. Configure agent access to the Suricata EVE file under the same principle. Install `security/wazuh/local-rules.xml` in the manager's local rules directory, check its IDs for conflicts, and validate samples with `wazuh-logtest` before restarting the manager and agents. Confirm new events in the private dashboard.
