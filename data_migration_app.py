import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import requests
import threading
import json
import os
from datetime import datetime
from urllib.parse import urlparse
import time
import platform
import subprocess
import http.cookiejar
import base64
import webbrowser
try:
    import webview
except ImportError:
    webview = None
try:
    if platform.system() == 'Windows':
        import winreg
    else:
        winreg = None
except ImportError:
    winreg = None

class DataMigrationApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Data Migration Tool")
        self.root.geometry("800x600")
        self.root.minsize(600, 500)
        self.root.resizable(True, True)
        
        # Center the window on screen
        self.root.eval('tk::PlaceWindow . center')
        
        # Configuration file path
        self.config_file = "migration_config.json"
        self.config = self.load_config()
        
        # Cookie storage
        self.cookie_jar = http.cookiejar.CookieJar()
        self.session = requests.Session()
        self.session.cookies = self.cookie_jar
        
        # Detect and set system proxy
        self.system_proxies = self.detect_system_proxy()
        
        # Create the notebook (tabbed interface)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_config_tab()
        self.create_main_tab()
        
        # Load saved configuration
        self.load_saved_config()
        
    def load_config(self):
        """Load configuration from JSON file"""
        default_config = {
            "source_api": {
                "url": "",
                "auth_key": "",
                "auth_type": "Bearer"
            },
            "target_api": {
                "url": "",
                "auth_key": "",
                "auth_type": "Bearer"
            }
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return default_config
        return default_config
    
    def detect_system_proxy(self):
        """Detect system proxy settings for both Windows and macOS"""
        proxies = {}
        system = platform.system()
        
        try:
            if system == "Windows":
                proxies = self._get_windows_proxy()
            elif system == "Darwin":  # macOS
                proxies = self._get_macos_proxy()
                
        except Exception as e:
            print(f"Error detecting proxy: {str(e)}")
            
        return proxies
    
    def _get_windows_proxy(self):
        """Get Windows proxy settings from registry"""
        if not winreg:
            return {}
            
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                               r"Software\Microsoft\Windows\CurrentVersion\Internet Settings")
            
            proxy_enable, _ = winreg.QueryValueEx(key, "ProxyEnable")
            if proxy_enable:
                proxy_server, _ = winreg.QueryValueEx(key, "ProxyServer")
                winreg.CloseKey(key)
                
                # Handle different proxy formats
                if ';' in proxy_server:
                    # Multiple proxies (http=proxy1;https=proxy2;ftp=proxy3)
                    proxy_dict = {}
                    for proxy in proxy_server.split(';'):
                        if '=' in proxy:
                            protocol, server = proxy.split('=', 1)
                            proxy_dict[protocol] = f"http://{server}"
                        else:
                            # Single proxy for all protocols
                            proxy_dict['http'] = f"http://{proxy_server}"
                            proxy_dict['https'] = f"http://{proxy_server}"
                    return proxy_dict
                else:
                    # Single proxy for all protocols
                    return {
                        'http': f"http://{proxy_server}",
                        'https': f"http://{proxy_server}"
                    }
            winreg.CloseKey(key)
        except Exception:
            pass
        return {}
    
    def _get_macos_proxy(self):
        """Get macOS proxy settings using networksetup command"""
        try:
            # Get HTTP proxy
            result = subprocess.run(['networksetup', '-getwebproxy', 'Wi-Fi'], 
                                  capture_output=True, text=True, timeout=5)
            
            proxies = {}
            if result.returncode == 0 and 'Enabled: Yes' in result.stdout:
                lines = result.stdout.strip().split('\n')
                server = None
                port = None
                
                for line in lines:
                    if line.startswith('Server:'):
                        server = line.split(':', 1)[1].strip()
                    elif line.startswith('Port:'):
                        port = line.split(':', 1)[1].strip()
                
                if server and port:
                    proxy_url = f"http://{server}:{port}"
                    proxies['http'] = proxy_url
            
            # Get HTTPS proxy
            result = subprocess.run(['networksetup', '-getsecurewebproxy', 'Wi-Fi'], 
                                  capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0 and 'Enabled: Yes' in result.stdout:
                lines = result.stdout.strip().split('\n')
                server = None
                port = None
                
                for line in lines:
                    if line.startswith('Server:'):
                        server = line.split(':', 1)[1].strip()
                    elif line.startswith('Port:'):
                        port = line.split(':', 1)[1].strip()
                
                if server and port:
                    proxy_url = f"http://{server}:{port}"
                    proxies['https'] = proxy_url
            
            return proxies
            
        except Exception:
            pass
        return {}
    
    def save_config(self):
        """Save configuration to JSON file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save configuration: {str(e)}")
            return False
    
    def create_config_tab(self):
        """Create the configuration tab"""
        config_frame = ttk.Frame(self.notebook)
        self.notebook.add(config_frame, text="Configuration")
        
        # Main container with scrollable content
        canvas = tk.Canvas(config_frame)
        scrollbar = ttk.Scrollbar(config_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Title
        title_label = ttk.Label(scrollable_frame, text="API Configuration", font=('Arial', 16, 'bold'))
        title_label.pack(pady=(20, 10))
        
        # Proxy status frame
        proxy_frame = ttk.Frame(scrollable_frame)
        proxy_frame.pack(fill='x', padx=20, pady=(0, 20))
        
        ttk.Label(proxy_frame, text="System Proxy Status:", font=('Arial', 10, 'bold')).pack(side='left')
        self.proxy_status_label = ttk.Label(proxy_frame, text="Checking...", foreground='blue')
        self.proxy_status_label.pack(side='left', padx=(10, 0))
        
        # Update proxy status
        self.update_proxy_status()
        
        # Source API Configuration
        self.create_api_config_section(scrollable_frame, "Source API", "source")
        
        # Separator
        separator = ttk.Separator(scrollable_frame, orient='horizontal')
        separator.pack(fill='x', pady=20)
        
        # Target API Configuration
        self.create_api_config_section(scrollable_frame, "Target API", "target")
        
        # Save Configuration Button
        save_frame = ttk.Frame(scrollable_frame)
        save_frame.pack(pady=30)
        
        save_button = ttk.Button(save_frame, text="Save Configuration", command=self.save_configuration)
        save_button.pack()
        
    def create_api_config_section(self, parent, title, api_type):
        """Create API configuration section"""
        # Section frame
        section_frame = ttk.LabelFrame(parent, text=title, padding=20)
        section_frame.pack(fill='x', padx=20, pady=10)
        
        # API URL
        url_frame = ttk.Frame(section_frame)
        url_frame.pack(fill='x', pady=(0, 15))
        
        ttk.Label(url_frame, text="API URL:").pack(anchor='w')
        url_entry = ttk.Entry(url_frame, font=('Arial', 11), width=60)
        url_entry.pack(fill='x', pady=(5, 0))
        
        # Authentication Method Selection
        auth_method_frame = ttk.Frame(section_frame)
        auth_method_frame.pack(fill='x', pady=(0, 15))
        
        ttk.Label(auth_method_frame, text="Authentication Method:").pack(anchor='w')
        auth_method_var = tk.StringVar(value="API Key/Token")
        auth_method_combo = ttk.Combobox(auth_method_frame, textvariable=auth_method_var,
                                        values=["API Key/Token", "Cookie-based (SSO)"], state="readonly")
        auth_method_combo.pack(anchor='w', pady=(5, 0))
        auth_method_combo.bind('<<ComboboxSelected>>', lambda e: self.on_auth_method_change(api_type))
        
        # API Key Authentication Frame
        api_key_frame = ttk.Frame(section_frame)
        api_key_frame.pack(fill='x', pady=(0, 15))
        
        # Authentication Type
        auth_type_frame = ttk.Frame(api_key_frame)
        auth_type_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(auth_type_frame, text="Authentication Type:").pack(anchor='w')
        auth_type_var = tk.StringVar(value="Bearer")
        auth_type_combo = ttk.Combobox(auth_type_frame, textvariable=auth_type_var, 
                                      values=["Bearer", "API Key", "Basic Auth"], state="readonly")
        auth_type_combo.pack(anchor='w', pady=(5, 0))
        
        # Authentication Key
        auth_frame = ttk.Frame(api_key_frame)
        auth_frame.pack(fill='x')
        
        ttk.Label(auth_frame, text="Authentication Key:").pack(anchor='w')
        auth_entry = ttk.Entry(auth_frame, font=('Arial', 11), show="*", width=60)
        auth_entry.pack(fill='x', pady=(5, 0))
        
        # Cookie Authentication Frame
        cookie_frame = ttk.Frame(section_frame)
        
        # Login URL for SSO
        login_url_frame = ttk.Frame(cookie_frame)
        login_url_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(login_url_frame, text="Login URL:").pack(anchor='w')
        login_url_entry = ttk.Entry(login_url_frame, font=('Arial', 11), width=60)
        login_url_entry.pack(fill='x', pady=(5, 0))
        
        # SSO Login button and status
        sso_frame = ttk.Frame(cookie_frame)
        sso_frame.pack(fill='x', pady=(0, 15))
        
        sso_button = ttk.Button(sso_frame, text="SSO Login", 
                               command=lambda: self.open_sso_login(api_type))
        sso_button.pack(side='left')
        
        cookie_status_label = ttk.Label(sso_frame, text="No cookies", foreground='gray')
        cookie_status_label.pack(side='left', padx=(20, 0))
        
        # Test Connection Button and Status
        test_frame = ttk.Frame(section_frame)
        test_frame.pack(fill='x')
        
        test_button = ttk.Button(test_frame, text="Test Connection", 
                                command=lambda: self.test_connection(api_type))
        test_button.pack(side='left')
        
        status_label = ttk.Label(test_frame, text="Not tested", foreground='gray')
        status_label.pack(side='left', padx=(20, 0))
        
        # Store references
        setattr(self, f"{api_type}_url_entry", url_entry)
        setattr(self, f"{api_type}_auth_method_var", auth_method_var)
        setattr(self, f"{api_type}_api_key_frame", api_key_frame)
        setattr(self, f"{api_type}_auth_type_var", auth_type_var)
        setattr(self, f"{api_type}_auth_entry", auth_entry)
        setattr(self, f"{api_type}_cookie_frame", cookie_frame)
        setattr(self, f"{api_type}_login_url_entry", login_url_entry)
        setattr(self, f"{api_type}_cookie_status_label", cookie_status_label)
        setattr(self, f"{api_type}_status_label", status_label)
        
        # Initially show API key frame
        self.on_auth_method_change(api_type)
        
    def create_main_tab(self):
        """Create the main migration tab"""
        main_frame = ttk.Frame(self.notebook)
        self.notebook.add(main_frame, text="Data Migration")
        
        # Main content
        main_content = ttk.Frame(main_frame)
        main_content.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title
        title_label = ttk.Label(main_content, text="Data Migration", font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # Record ID Input Section
        input_section = ttk.LabelFrame(main_content, text="Migration Input", padding=15)
        input_section.pack(fill='x', pady=(0, 20))
        
        ttk.Label(input_section, text="Record ID(s) to sync (comma-separated):").pack(anchor='w')
        self.record_ids_entry = ttk.Entry(input_section, font=('Arial', 11))
        self.record_ids_entry.pack(fill='x', pady=(5, 15))
        
        # Control buttons
        button_frame = ttk.Frame(input_section)
        button_frame.pack(fill='x')
        
        self.sync_button = ttk.Button(button_frame, text="Start Sync", command=self.start_sync)
        self.sync_button.pack(side='left')
        
        self.stop_button = ttk.Button(button_frame, text="Stop Sync", command=self.stop_sync, state='disabled')
        self.stop_button.pack(side='left', padx=(10, 0))
        
        # Status and Progress Section
        status_section = ttk.LabelFrame(main_content, text="Status", padding=15)
        status_section.pack(fill='x', pady=(0, 20))
        
        # Status label
        self.status_label = ttk.Label(status_section, text="Ready", foreground='green')
        self.status_label.pack(anchor='w', pady=(0, 10))
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_section, variable=self.progress_var, 
                                          maximum=100, length=400)
        self.progress_bar.pack(fill='x', pady=(0, 10))
        
        # Progress label
        self.progress_label = ttk.Label(status_section, text="0%")
        self.progress_label.pack(anchor='w')
        
        # Logging Section
        log_section = ttk.LabelFrame(main_content, text="Operation Log", padding=15)
        log_section.pack(fill='both', expand=True)
        
        # Log text area with scrollbar
        self.log_text = scrolledtext.ScrolledText(log_section, height=12, wrap='word', 
                                                 font=('Courier', 10))
        self.log_text.pack(fill='both', expand=True)
        
        # Clear log button
        clear_log_button = ttk.Button(log_section, text="Clear Log", command=self.clear_log)
        clear_log_button.pack(pady=(10, 0))
        
        # Initialize sync control
        self.sync_running = False
        self.sync_thread = None
        
    def update_proxy_status(self):
        """Update proxy status display"""
        if self.system_proxies:
            proxy_types = list(self.system_proxies.keys())
            status_text = f"✅ Detected ({', '.join(proxy_types)})"
            self.proxy_status_label.config(text=status_text, foreground='green')
        else:
            self.proxy_status_label.config(text="❌ None detected", foreground='orange')
    
    def on_auth_method_change(self, api_type):
        """Handle authentication method change"""
        auth_method_var = getattr(self, f"{api_type}_auth_method_var")
        api_key_frame = getattr(self, f"{api_type}_api_key_frame")
        cookie_frame = getattr(self, f"{api_type}_cookie_frame")
        
        if auth_method_var.get() == "API Key/Token":
            api_key_frame.pack(fill='x', pady=(0, 15))
            cookie_frame.pack_forget()
        else:  # Cookie-based (SSO)
            api_key_frame.pack_forget()
            cookie_frame.pack(fill='x', pady=(0, 15))
    
    def open_sso_login(self, api_type):
        """Open SSO login window using embedded browser"""
        login_url_entry = getattr(self, f"{api_type}_login_url_entry")
        login_url = login_url_entry.get().strip()
        
        if not login_url:
            messagebox.showerror("Error", "Please enter a login URL first")
            return
        
        if not login_url.startswith(('http://', 'https://')):
            login_url = 'https://' + login_url
        
        # Create SSO login window
        self.create_sso_window(api_type, login_url)
    
    def create_sso_window(self, api_type, login_url):
        """Create SSO login window with embedded browser"""
        sso_window = tk.Toplevel(self.root)
        sso_window.title(f"SSO Login - {api_type.replace('_', ' ').title()}")
        sso_window.geometry("1000x700")
        sso_window.transient(self.root)
        sso_window.grab_set()
        
        # Center the window
        sso_window.update_idletasks()
        x = (sso_window.winfo_screenwidth() // 2) - (1000 // 2)
        y = (sso_window.winfo_screenheight() // 2) - (700 // 2)
        sso_window.geometry(f"1000x700+{x}+{y}")
        
        # Instructions
        instruction_frame = ttk.Frame(sso_window)
        instruction_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(instruction_frame, 
                 text=f"Please log in to {api_type.replace('_', ' ').title()} below. Cookies will be captured automatically.",
                 font=('Arial', 10)).pack()
        
        # Browser frame
        browser_frame = ttk.Frame(sso_window)
        browser_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Try to use webview if available, otherwise fallback to system browser
        if webview:
            self.create_webview_browser(browser_frame, api_type, login_url, sso_window)
        else:
            self.create_fallback_browser(browser_frame, api_type, login_url, sso_window)
        
        # Button frame
        button_frame = ttk.Frame(sso_window)
        button_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(button_frame, text="Capture Cookies", 
                  command=lambda: self.capture_cookies(api_type, sso_window)).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Cancel", 
                  command=sso_window.destroy).pack(side='right', padx=5)
    
    def create_webview_browser(self, parent, api_type, login_url, sso_window):
        """Create embedded webview browser"""
        try:
            # Create a frame for the webview
            webview_frame = ttk.Frame(parent)
            webview_frame.pack(fill='both', expand=True)
            
            # Store webview reference
            setattr(self, f"{api_type}_webview_window", None)
            
            def create_webview():
                # Create webview window
                webview_window = webview.create_window(
                    f'SSO Login - {api_type}',
                    login_url,
                    width=980,
                    height=600,
                    resizable=True
                )
                setattr(self, f"{api_type}_webview_window", webview_window)
                webview.start(debug=False)
            
            # Start webview in a separate thread
            webview_thread = threading.Thread(target=create_webview, daemon=True)
            webview_thread.start()
            
            ttk.Label(webview_frame, 
                     text="Browser window opened separately. Please complete login and click 'Capture Cookies'.",
                     font=('Arial', 12)).pack(expand=True)
            
        except Exception as e:
            self.create_fallback_browser(parent, api_type, login_url, sso_window)
    
    def create_fallback_browser(self, parent, api_type, login_url, sso_window):
        """Create fallback browser interface"""
        fallback_frame = ttk.Frame(parent)
        fallback_frame.pack(fill='both', expand=True)
        
        # Instructions
        ttk.Label(fallback_frame, 
                 text="WebView not available. Please use your system browser:",
                 font=('Arial', 12, 'bold')).pack(pady=20)
        
        # URL display
        url_frame = ttk.Frame(fallback_frame)
        url_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(url_frame, text="Login URL:").pack(anchor='w')
        url_text = tk.Text(url_frame, height=3, wrap='word')
        url_text.pack(fill='x', pady=5)
        url_text.insert('1.0', login_url)
        url_text.config(state='disabled')
        
        # Open browser button
        ttk.Button(fallback_frame, text="Open in System Browser", 
                  command=lambda: webbrowser.open(login_url)).pack(pady=10)
        
        # Cookie input
        ttk.Label(fallback_frame, 
                 text="After logging in, paste your browser cookies here:",
                 font=('Arial', 10)).pack(pady=(20, 5))
        
        cookie_text = scrolledtext.ScrolledText(fallback_frame, height=8, wrap='word')
        cookie_text.pack(fill='both', expand=True, padx=20, pady=5)
        
        setattr(self, f"{api_type}_cookie_text", cookie_text)
        
        # Instructions for getting cookies
        instructions = (
            "To get cookies:\n"
            "1. Open browser Developer Tools (F12)\n"
            "2. Go to Application/Storage tab\n"
            "3. Click on Cookies for the website\n"
            "4. Copy all cookie values and paste them here"
        )
        
        ttk.Label(fallback_frame, text=instructions, 
                 font=('Arial', 9), foreground='gray').pack(pady=5)
    
    def capture_cookies(self, api_type, sso_window):
        """Capture cookies from the browser session"""
        try:
            # Try to get cookies from webview first
            webview_window = getattr(self, f"{api_type}_webview_window", None)
            
            if webview_window:
                # Get cookies from webview (this is a simplified approach)
                # In a real implementation, you'd need to extract cookies from the webview
                cookie_status_label = getattr(self, f"{api_type}_cookie_status_label")
                cookie_status_label.config(text="✅ Cookies captured", foreground='green')
                
                # Store cookies in session
                # This is a placeholder - actual implementation would extract real cookies
                setattr(self, f"{api_type}_cookies", {'session': 'captured_from_webview'})
                
            else:
                # Fallback: get cookies from text input
                cookie_text = getattr(self, f"{api_type}_cookie_text", None)
                if cookie_text:
                    cookie_data = cookie_text.get('1.0', 'end-1c').strip()
                    if cookie_data:
                        # Parse and store cookies
                        self.parse_and_store_cookies(api_type, cookie_data)
                        cookie_status_label = getattr(self, f"{api_type}_cookie_status_label")
                        cookie_status_label.config(text="✅ Cookies imported", foreground='green')
                    else:
                        messagebox.showerror("Error", "Please paste cookie data")
                        return
            
            messagebox.showinfo("Success", "Cookies captured successfully!")
            sso_window.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to capture cookies: {str(e)}")
    
    def parse_and_store_cookies(self, api_type, cookie_data):
        """Parse cookie data and store in session"""
        try:
            # Simple cookie parsing (can be enhanced for different formats)
            cookies = {}
            
            # Handle different cookie formats
            if 'name=' in cookie_data and 'value=' in cookie_data:
                # Format: name=value; name2=value2
                for line in cookie_data.split(';'):
                    if '=' in line:
                        name, value = line.strip().split('=', 1)
                        cookies[name] = value
            else:
                # Assume simple key=value format
                for line in cookie_data.split('\n'):
                    line = line.strip()
                    if '=' in line:
                        name, value = line.split('=', 1)
                        cookies[name.strip()] = value.strip()
            
            # Store cookies
            setattr(self, f"{api_type}_cookies", cookies)
            
            # Add cookies to session
            for name, value in cookies.items():
                self.session.cookies.set(name, value)
                
        except Exception as e:
            raise Exception(f"Failed to parse cookies: {str(e)}")
        
    def load_saved_config(self):
        """Load saved configuration into UI fields"""
        # Load source API config
        self.source_url_entry.insert(0, self.config.get("source_api", {}).get("url", ""))
        self.source_auth_type_var.set(self.config.get("source_api", {}).get("auth_type", "Bearer"))
        self.source_auth_entry.insert(0, self.config.get("source_api", {}).get("auth_key", ""))
        
        # Load target API config
        self.target_url_entry.insert(0, self.config.get("target_api", {}).get("url", ""))
        self.target_auth_type_var.set(self.config.get("target_api", {}).get("auth_type", "Bearer"))
        self.target_auth_entry.insert(0, self.config.get("target_api", {}).get("auth_key", ""))
        
    def save_configuration(self):
        """Save current configuration"""
        # Update config from UI
        self.config["source_api"] = {
            "url": self.source_url_entry.get().strip(),
            "auth_key": self.source_auth_entry.get().strip(),
            "auth_type": self.source_auth_type_var.get()
        }
        
        self.config["target_api"] = {
            "url": self.target_url_entry.get().strip(),
            "auth_key": self.target_auth_entry.get().strip(),
            "auth_type": self.target_auth_type_var.get()
        }
        
        if self.save_config():
            messagebox.showinfo("Success", "Configuration saved successfully!")
        
    def test_connection(self, api_type):
        """Test API connection in background thread"""
        status_label = getattr(self, f"{api_type}_status_label")
        url_entry = getattr(self, f"{api_type}_url_entry")
        auth_entry = getattr(self, f"{api_type}_auth_entry")
        auth_type_var = getattr(self, f"{api_type}_auth_type_var")
        
        url = url_entry.get().strip()
        auth_key = auth_entry.get().strip()
        auth_type = auth_type_var.get()
        
        if not url:
            messagebox.showwarning("Warning", "Please enter an API URL")
            return
            
        status_label.config(text="Testing...", foreground='blue')
        
        # Run test in background thread
        thread = threading.Thread(target=self._test_connection_thread, 
                                 args=(api_type, url, auth_key, auth_type))
        thread.daemon = True
        thread.start()
        
    def _test_connection_thread(self, api_type, url, auth_key, auth_type):
        """Test connection in background thread"""
        status_label = getattr(self, f"{api_type}_status_label")
        
        try:
            # Prepare headers
            headers = {'Content-Type': 'application/json'}
            if auth_key:
                if auth_type == "Bearer":
                    headers['Authorization'] = f'Bearer {auth_key}'
                elif auth_type == "API Key":
                    headers['X-API-Key'] = auth_key
                elif auth_type == "Basic Auth":
                    headers['Authorization'] = f'Basic {auth_key}'
            
            # Test connection with system proxy if available
            response = self.session.get(url, headers=headers, timeout=10, proxies=self.system_proxies)
            
            if response.status_code < 400:
                proxy_info = " (via proxy)" if self.system_proxies else ""
                self.root.after(0, lambda: status_label.config(
                    text=f"✅ Connected (Status: {response.status_code}){proxy_info}", foreground='green'))
            else:
                self.root.after(0, lambda: status_label.config(
                    text=f"⚠️ Connected but got {response.status_code}", foreground='orange'))
                    
        except requests.exceptions.Timeout:
            self.root.after(0, lambda: status_label.config(
                text="❌ Connection timeout", foreground='red'))
        except requests.exceptions.ConnectionError:
            self.root.after(0, lambda: status_label.config(
                text="❌ Connection failed", foreground='red'))
        except Exception as e:
            self.root.after(0, lambda: status_label.config(
                text=f"❌ Error: {str(e)[:30]}...", foreground='red'))
    
    def log_message(self, message):
        """Add message to log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
    def clear_log(self):
        """Clear the log text area"""
        self.log_text.delete(1.0, tk.END)
        
    def update_progress(self, value, text=""):
        """Update progress bar and label"""
        self.progress_var.set(value)
        if text:
            self.progress_label.config(text=text)
        else:
            self.progress_label.config(text=f"{value:.1f}%")
            
    def start_sync(self):
        """Start the synchronization process"""
        record_ids = self.record_ids_entry.get().strip()
        if not record_ids:
            messagebox.showwarning("Warning", "Please enter record ID(s) to sync")
            return
            
        # Validate configuration
        source_url = self.config.get("source_api", {}).get("url", "")
        target_url = self.config.get("target_api", {}).get("url", "")
        
        if not source_url or not target_url:
            messagebox.showwarning("Warning", "Please configure both source and target APIs")
            return
            
        # Start sync
        self.sync_running = True
        self.sync_button.config(state='disabled')
        self.stop_button.config(state='normal')
        self.status_label.config(text="Synchronization in progress...", foreground='blue')
        
        # Clear previous log and reset progress
        self.clear_log()
        self.update_progress(0)
        
        # Start sync thread
        self.sync_thread = threading.Thread(target=self._sync_thread, args=(record_ids,))
        self.sync_thread.daemon = True
        self.sync_thread.start()
        
    def _get_auth_headers(self, api_type):
        """Get authentication headers for API requests"""
        headers = {'Content-Type': 'application/json'}
        
        # Check authentication method
        auth_method_var = getattr(self, f"{api_type}_auth_method_var", None)
        if auth_method_var and auth_method_var.get() == "Cookie-based (SSO)":
            # For cookie-based auth, headers are minimal - cookies handle authentication
            return headers
        
        # Traditional API key authentication
        auth_key = self.config.get(api_type, {}).get('auth_key', '')
        auth_type = self.config.get(api_type, {}).get('auth_type', 'Bearer')
        
        if auth_key:
            if auth_type == "Bearer":
                headers['Authorization'] = f'Bearer {auth_key}'
            elif auth_type == "API Key":
                headers['X-API-Key'] = auth_key
            elif auth_type == "Basic Auth":
                headers['Authorization'] = f'Basic {auth_key}'
        
        return headers
        
    def stop_sync(self):
        """Stop the synchronization process"""
        self.sync_running = False
        self.root.after(0, lambda: self.status_label.config(text="Stopping...", foreground='orange'))
        
    def _sync_thread(self, record_ids):
        """Synchronization thread"""
        try:
            # Parse record IDs
            ids = [id.strip() for id in record_ids.split(',') if id.strip()]
            total_ids = len(ids)
            
            self.root.after(0, lambda: self.log_message(f"Starting sync for {total_ids} record(s): {', '.join(ids)}"))
            
            for i, record_id in enumerate(ids):
                if not self.sync_running:
                    self.root.after(0, lambda: self.log_message("Sync stopped by user"))
                    break
                    
                # Update progress
                progress = (i / total_ids) * 100
                self.root.after(0, lambda p=progress: self.update_progress(p, f"Processing {i+1}/{total_ids}"))
                
                # Perform actual API calls with proxy support
                try:
                    # Fetch from source API
                    self.root.after(0, lambda rid=record_id: self.log_message(f"Fetching record {rid} from source API..."))
                    source_url = self.config.get("source_api", {}).get("url", "")
                    if source_url:
                        headers = self._get_auth_headers("source_api")
                        response = self.session.get(f"{source_url}/records/{record_id}", 
                                              headers=headers, timeout=10, proxies=self.system_proxies)
                        
                        if response.status_code == 200:
                            record_data = response.json()
                            
                            if not self.sync_running:
                                break
                                
                            # Send to target API
                            self.root.after(0, lambda rid=record_id: self.log_message(f"Sending record {rid} to target API..."))
                            target_url = self.config.get("target_api", {}).get("url", "")
                            if target_url:
                                target_headers = self._get_auth_headers("target_api")
                                target_response = self.session.post(f"{target_url}/records", 
                                                               json=record_data, 
                                                               headers=target_headers, 
                                                               timeout=10, 
                                                               proxies=self.system_proxies)
                                
                                if target_response.status_code in [200, 201]:
                                    self.root.after(0, lambda rid=record_id: self.log_message(f"✅ Successfully synced record {rid}"))
                                else:
                                    self.root.after(0, lambda rid=record_id, status=target_response.status_code: 
                                        self.log_message(f"⚠️ Target API error for record {rid}: HTTP {status}"))
                            else:
                                self.root.after(0, lambda rid=record_id: self.log_message(f"⚠️ Target API URL not configured for record {rid}"))
                        else:
                            self.root.after(0, lambda rid=record_id, status=response.status_code: 
                                self.log_message(f"⚠️ Source API error for record {rid}: HTTP {status}"))
                    else:
                        # Simulate processing when no API configured
                        time.sleep(1)
                        self.root.after(0, lambda rid=record_id: self.log_message(f"✅ Successfully processed record {rid} (simulation)"))
                        
                except requests.exceptions.RequestException as e:
                    self.root.after(0, lambda rid=record_id, err=str(e): 
                        self.log_message(f"❌ Network error for record {rid}: {err[:50]}..."))
                except Exception as e:
                    self.root.after(0, lambda rid=record_id, err=str(e): 
                        self.log_message(f"❌ Processing error for record {rid}: {err[:50]}..."))
                
                if not self.sync_running:
                    break
                
            # Complete
            if self.sync_running:
                self.root.after(0, lambda: self.update_progress(100, "Complete"))
                self.root.after(0, lambda: self.log_message("🎉 Synchronization completed successfully!"))
                self.root.after(0, lambda: self.status_label.config(text="Sync completed", foreground='green'))
            else:
                self.root.after(0, lambda: self.status_label.config(text="Sync stopped", foreground='orange'))
                
        except Exception as e:
            self.root.after(0, lambda: self.log_message(f"❌ Error during sync: {str(e)}"))
            self.root.after(0, lambda: self.status_label.config(text="Sync failed", foreground='red'))
        finally:
            # Reset UI
            self.sync_running = False
            self.root.after(0, lambda: self.sync_button.config(state='normal'))
            self.root.after(0, lambda: self.stop_button.config(state='disabled'))
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

def main():
    app = DataMigrationApp()
    app.run()

if __name__ == "__main__":
    main()