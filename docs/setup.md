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

## Implemented monitoring

The monitoring setup uses Elasticsearch and Kibana from the secured lab's
`compose.siem.yaml` overlay. Follow
[`secured mini bank/docs/yara-elastic.md`](../secured%20mini%20bank/docs/yara-elastic.md)
to start the stack, import the dashboard, and publish YARA and DevSecOps results.
YARA scans source files locally; Elasticsearch receives scan metadata and
per-file results, not source contents. Suricata and Wazuh are not used by this
project and are not required for the demonstrations.
