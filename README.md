
# iPhone Backup Decrypt

A tool for decrypting iPhone backups.

The starting point for this project was actually very small. I just wanted to grab a single .json config file from an old game in an iPhone backup to restore it to the latest version.

At the time, I thought, how hard could it really be? But what followed was a series of challenges. Such as handling AES-256 encryption and researching the Manifest.db index structure to solving the mess of Domain Mapping.

To achieve that one tiny goal, I ended up learning how to transfer data via Raspberry Pi and SFTP, set up Python virtual environments, and ultimately wrote this automated cross-platform tool.

It's a classic case of "buying a whole cow just for a glass of milk," but I truly enjoyed the process of turning a complex procedure into a single command line. 

Woooooo! 

## Key Features

- **Full Decryption**: Supports AES-256 encrypted backups made via Finder/iTunes.
- **Smart Domain Mapping**: Automatically identifies App names (e.g., `AppDomain-com.apple.mobilesafari` → `Safari`) by reading internal `Info.plist` files.
- **Automated Setup**: Includes entry scripts that handle virtual environment (`.venv`) creation and dependency installation automatically.
- **Cross-Platform**: Optimized for macOS, Linux, and Windows.

## Installation & Usage

Run this if it's your first use:
```bash
chmod +x start.sh
```
Then run the start scripts for your platform to start.
For macOS/Linux:
```bash
./start.sh --backup <UDID_FOLDER_NAME> --password <YOUR_BACKUP_PASSWORD>
```
For windows:
```batch
start.bat --backup <UDID_FOLDER_NAME> --password <YOUR_BACKUP_PASSWORD>
```

## Requirements
- Python 3.8+
- See `requirements.txt` for dependencies

## License

LICENSE.txt

## Contributing

Pull requests are welcome. For major changes, please open an issue first.
