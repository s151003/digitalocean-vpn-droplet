# Data Model: GUI Droplet VPN Provisioning

## ProvisionRequest

- `api_token`: DigitalOcean API token, held in memory
- `region_slug`: selected DigitalOcean region slug
- `size_slug`: selected Droplet size slug
- `ssh_key_id`: selected DigitalOcean SSH key id
- `ssh_private_key_path`: local path for the matching private key
- `droplet_name`: Droplet name
- `output_dir`: local directory for generated connection profile

## DropletInfo

- `id`: DigitalOcean Droplet id
- `name`: Droplet name
- `status`: provider status
- `ip_address`: public IPv4 address

## VpnProfile

- `server_ip`: public server address
- `remote_path`: profile path on the Droplet
- `local_path`: downloaded profile path
- `protocol`: OpenVPN protocol
- `port`: OpenVPN port

## ProvisionEvent

- `message`: human-readable progress or error text
- `level`: `info`, `warning`, or `error`
