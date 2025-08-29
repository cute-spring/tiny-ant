# Data Migration Tool

A comprehensive Tkinter-based desktop application for migrating data between two web systems using RESTful APIs.

## Files

- `hello_app.py` - Main application file
- `build.py` - Build script to create Windows executable
- `requirements.txt` - Python dependencies
- `README.md` - This file
- `migration_config.json` - Configuration storage (auto-generated)

## Features

### Configuration Tab
- **API Configuration**: Separate fields for source and target API URLs
- **Authentication Support**: Multiple auth types (Bearer, API Key, Basic Auth, Cookie-based SSO)
- **SSO Login Support**: Embedded WebKit browser for Single Sign-On authentication
- **Cookie Management**: Automatic cookie extraction and management for authenticated sessions
- **Connection Testing**: Real-time connectivity verification for both APIs
- **Persistent Storage**: Configuration saved to JSON file for future sessions
- **Security**: Authentication keys are masked in the UI
- **Automatic Proxy Detection**: Detects and uses system proxy settings for both Windows and macOS

### Data Migration Tab
- **Record Input**: Support for single or multiple record IDs (comma-separated)
- **Sync Control**: Start/Stop buttons for migration process control
- **Real-time Logging**: Timestamped operation logs with detailed progress
- **Progress Tracking**: Visual progress bar with percentage and status updates
- **Status Indicators**: Color-coded status messages for immediate feedback
- **Threading**: Non-blocking UI during API operations

### Technical Features
- **Multi-threaded Architecture**: Non-blocking UI with background processing
- **Smart Proxy Support**: Automatic system proxy detection and configuration
- **SSO Integration**: Embedded WebKit browser for seamless authentication
- **Cookie Management**: Automatic session cookie extraction and handling
- **Robust Error Handling**: Comprehensive exception management and user feedback
- **Cross-platform Compatibility**: Native support for Windows, macOS, and Linux
- **Secure Authentication**: Multiple authentication methods including SSO with secure credential handling
- **Real-time Monitoring**: Live connection testing and status updates
- **Persistent Configuration**: JSON-based configuration storage and retrieval
- **Fallback Mechanisms**: Graceful degradation when WebKit is unavailable
- **Resizable Interface**: Adaptive window sizing with minimum constraints
- **Scrollable Content**: Handles large amounts of log data efficiently
- **Modern UI**: Clean, professional interface design
- **Cross-platform Packaging**: Can be packaged for Windows, macOS, and Linux using PyInstaller
- **Automated Building**: GitHub Actions workflow for cross-platform builds

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python hello_app.py
   ```

## Configuration

On first run, configure your APIs in the Configuration tab:

1. **Source API**: Enter the URL and authentication details for your source system
2. **Target API**: Enter the URL and authentication details for your target system
3. **Test Connections**: Use the "Test Connection" buttons to verify connectivity
4. **Save Configuration**: Click "Save Configuration" to persist settings

Configuration is automatically saved to `migration_config.json` in the application directory.

### SSO and Cookie Authentication

The application now supports Single Sign-On (SSO) authentication through cookie-based sessions:

#### Authentication Methods
1. **Traditional API Authentication**:
   - Bearer tokens
   - API keys (header-based)
   - Basic authentication

2. **Cookie-based SSO Authentication**:
   - Embedded WebKit browser for login
   - Automatic cookie extraction
   - Session management
   - Fallback to manual cookie input

#### SSO Login Process
1. Select "Cookie-based (SSO)" as authentication method
2. Enter the login URL for the target website
3. Click "SSO Login" to open embedded browser
4. Complete authentication in the browser window
5. Click "Capture Cookies" to extract session cookies
6. Cookies are automatically used for all API requests

#### WebKit Integration
- **Embedded Browser**: Uses system WebKit for seamless login experience
- **Cookie Extraction**: Automatically captures authentication cookies
- **Fallback Support**: Manual cookie input when WebKit is unavailable
- **Cross-platform**: Works on both Windows and macOS

#### Security Features
- **Secure Storage**: Cookies stored in memory during session
- **Session Management**: Automatic cookie handling for requests
- **Error Handling**: Graceful fallback for authentication failures

### Proxy Support

The application automatically detects system proxy settings:

**Windows**: Reads proxy configuration from Windows Registry
- Supports single proxy for all protocols
- Supports protocol-specific proxies (http=proxy1;https=proxy2)
- Automatically applies to all API requests

**macOS**: Uses `networksetup` command to detect proxy settings
- Detects HTTP and HTTPS proxy configurations
- Works with Wi-Fi and other network interfaces
- Seamlessly integrates with corporate network setups

Proxy status is displayed in the Configuration tab, showing whether system proxy is detected and active.

## Usage

1. **Configure APIs**: Set up source and target API endpoints in the Configuration tab
2. **Test Connections**: Verify both APIs are accessible
3. **Enter Record IDs**: In the Data Migration tab, enter the record ID(s) to sync
4. **Start Migration**: Click "Start Sync" to begin the data migration process
5. **Monitor Progress**: Watch the real-time logs and progress bar
6. **Stop if Needed**: Use "Stop Sync" to halt the process at any time

## Running the Application

### Method 1: Run Python Script Directly

```bash
python hello_app.py
```

### Method 2: Build and Run Windows Executable

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Build the executable:**
   ```bash
   python build.py
   ```
   
   Or manually with PyInstaller:
   ```bash
   pyinstaller --onefile --windowed --name=DataMigrationTool hello_app.py
   ```

3. **Run the executable:**
   - Navigate to the `dist` folder
   - Double-click `DataMigrationTool.exe`
   - Or run from command line: `dist/DataMigrationTool.exe`

## Requirements

- Python 3.6 or higher
- tkinter (usually included with Python)
- requests library for HTTP operations
- PyInstaller (for building executable)

## Building for Windows

**Important Note**: PyInstaller creates platform-specific executables. This means:
- Building on macOS creates macOS executables (.app bundles)
- Building on Windows creates Windows executables (.exe files)
- Building on Linux creates Linux executables

### To Create Windows .exe Files:

**Option 1: Build on Windows Machine**
1. Copy this project to a Windows 10/11 machine
2. Install Python 3.6+ on Windows
3. Run the build commands:
   ```cmd
   pip install -r requirements.txt
   python build.py
   ```
4. The .exe file will be created in the `dist` folder

**Option 2: Use Virtual Machine**
1. Set up a Windows VM on your current machine
2. Follow the same steps as Option 1 inside the VM

**Option 3: Use GitHub Actions or CI/CD**
1. Set up automated builds using GitHub Actions
2. Build for multiple platforms automatically

The executable created by PyInstaller will work on:
- Windows 10
- Windows 11
- No Python installation required on target machine

## Project Structure

```
data-migration-tool/
├── hello_app.py          # Main application file
├── build.py              # Build script for packaging
├── requirements.txt      # Python dependencies
├── README.md            # This documentation
├── migration_config.json # Configuration storage (auto-generated)
├── DataMigrationTool.spec # PyInstaller spec file (auto-generated)
├── .github/
│   └── workflows/
│       └── build.yml    # GitHub Actions for cross-platform builds
├── build/               # Temporary build files (can be deleted)
└── dist/                # Output directory for executables
    ├── DataMigrationTool         # macOS executable
    └── DataMigrationTool.app/    # macOS app bundle
```

## Application Testing

The application has been successfully tested on macOS:

✅ **Python Script Testing**:
- Direct execution: `python hello_app.py` - **SUCCESS**
- Configuration tab displays correctly with API setup fields
- Data migration tab functions properly with logging and progress tracking
- JSON configuration file creation and loading works correctly
- Real-time API connectivity testing functions properly
- Threading prevents UI freezing during operations
- Resizable functionality works as expected
- Minimize/maximize controls function properly

✅ **Executable Testing**:
- PyInstaller build: **SUCCESS**
- Executable runs without errors
- All data migration features work in packaged version
- Configuration persistence works correctly
- API testing and data sync operations function properly
- Progress tracking and logging work as expected

## Architecture

- **Object-Oriented Design**: Clean separation of concerns with the `DataMigrationApp` class
- **Event-Driven UI**: Responsive interface with proper event handling
- **Background Processing**: Threading prevents UI freezing during API calls
- **Configuration Management**: JSON-based persistent storage
- **Error Resilience**: Comprehensive exception handling throughout

## Notes

- The executable file will be created in the `dist` folder
- The build process creates temporary files in `build` folder (can be deleted)
- The executable is self-contained and portable
- Configuration files are saved in the same directory as the application
- For Windows .exe files, build on a Windows machine or use the GitHub Actions workflow
- The GitHub Actions workflow automatically builds for Windows, macOS, and Linux
- Authentication credentials are masked in the UI for security
- The application supports various authentication methods for different API types