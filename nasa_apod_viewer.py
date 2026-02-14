import tkinter as tk
from tkinter import ttk, scrolledtext
import requests
from PIL import Image, ImageTk
from io import BytesIO
import threading
from datetime import datetime


class NASAApodViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("NASA Astronomy Picture of the Day")
        self.root.geometry("800x700")
        self.root.minsize(600, 500)
        
        # NASA API configuration
        self.API_KEY = "rQuVgZsjBjF1KTdtgCwzGsV5mxQOETs1Dr00TqNI"
        self.API_URL = "https://api.nasa.gov/planetary/apod"
        
        # Variables
        self.current_image = None
        self.loading_label = None
        
        # Create UI
        self.create_widgets()
        
        # Load initial APOD
        self.load_apod()
    
    def create_widgets(self):
        """Create GUI widgets"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for resizing
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title frame
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        title_frame.columnconfigure(1, weight=1)
        
        # Title label
        title_label = ttk.Label(title_frame, text="NASA Astronomy Picture of the Day", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2)
        
        # Date frame
        date_frame = ttk.Frame(main_frame)
        date_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        date_frame.columnconfigure(1, weight=1)
        
        # Date label
        ttk.Label(date_frame, text="Date:", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=(0, 5))
        self.date_var = tk.StringVar()
        date_entry = ttk.Entry(date_frame, textvariable=self.date_var, width=12)
        date_entry.grid(row=0, column=1, padx=(0, 10))
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Today button
        today_btn = ttk.Button(date_frame, text="Today", command=self.load_today_apod)
        today_btn.grid(row=0, column=2, padx=(0, 5))
        
        # Load button
        load_btn = ttk.Button(date_frame, text="Load APOD", command=self.load_specific_date)
        load_btn.grid(row=0, column=3)
        
        # Content frame
        content_frame = ttk.Frame(main_frame)
        content_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        content_frame.columnconfigure(0, weight=1)
        content_frame.rowconfigure(1, weight=1)
        
        # Title of picture
        self.title_label = ttk.Label(content_frame, text="", 
                                    font=("Arial", 14, "bold"), wraplength=700)
        self.title_label.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Image frame
        self.image_frame = ttk.Frame(content_frame)
        self.image_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.image_frame.columnconfigure(0, weight=1)
        self.image_frame.rowconfigure(0, weight=1)
        
        # Image label (initially empty)
        self.image_label = ttk.Label(self.image_frame, anchor=tk.CENTER)
        self.image_label.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Info text area
        self.info_text = scrolledtext.ScrolledText(content_frame, height=8, wrap=tk.WORD)
        self.info_text.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, pady=(15, 0))
        
        # Generate button
        self.generate_button = ttk.Button(button_frame, text="Get Random APOD", 
                                         command=self.load_random_apod)
        self.generate_button.grid(row=0, column=0, padx=5)
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="", 
                                     font=("Arial", 10))
        self.status_label.grid(row=4, column=0, pady=(10, 0))
    
    def show_loading(self):
        """Show loading indicator"""
        if self.loading_label is None:
            self.loading_label = ttk.Label(self.image_frame, text="Loading APOD...", 
                                          font=("Arial", 12))
            self.loading_label.grid(row=0, column=0)
        
        self.generate_button.config(state="disabled")
        self.status_label.config(text="Loading astronomy picture...")
    
    def hide_loading(self):
        """Hide loading indicator"""
        if self.loading_label:
            self.loading_label.destroy()
            self.loading_label = None
        
        self.generate_button.config(state="normal")
    
    def load_apod(self, date=None, random=False):
        """Load APOD from API in separate thread"""
        def load_apod_thread():
            try:
                self.show_loading()
                
                # Prepare API parameters
                params = {
                    'api_key': self.API_KEY,
                    'thumbs': 'True'
                }
                
                if date:
                    params['date'] = date
                elif random:
                    params['count'] = 10  # Get multiple random APODs
                
                # Make API request
                response = requests.get(self.API_URL, params=params)
                response.raise_for_status()
                data = response.json()
                
                # Handle different response formats
                if isinstance(data, list):
                    # Find first image APOD from random selection
                    apod_data = None
                    for item in data:
                        if item.get('media_type') == 'image':
                            apod_data = item
                            break
                    # If no image found, take first item
                    if apod_data is None:
                        apod_data = data[0]
                else:
                    apod_data = data
                
                # Only process images
                if apod_data.get('media_type') == 'image':
                    # Download image
                    image_url = apod_data['url']
                    image_response = requests.get(image_url)
                    image_response.raise_for_status()
                    
                    # Process image
                    image_data = BytesIO(image_response.content)
                    pil_image = Image.open(image_data)
                    
                    # Update UI in main thread
                    self.root.after(0, self.update_apod, pil_image, apod_data)
                else:
                    # Skip non-image content
                    self.root.after(0, self.handle_error, "Selected APOD is not an image. Try again!")
                
            except Exception as e:
                self.root.after(0, self.handle_error, str(e))
        
        # Start loading in separate thread
        thread = threading.Thread(target=load_apod_thread)
        thread.daemon = True
        thread.start()
    
    def update_apod(self, pil_image, apod_data):
        """Update displayed APOD image"""
        try:
            # Resize image to fit window
            max_width = 700
            max_height = 400
            pil_image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            self.current_image = ImageTk.PhotoImage(pil_image)
            
            # Clear previous content
            for widget in self.image_frame.winfo_children():
                if widget != self.image_label:
                    widget.destroy()
            
            # Update image label
            self.image_label.config(image=self.current_image)
            self.image_label.image = self.current_image  # Keep reference
            
            # Update title and info
            self.title_label.config(text=apod_data.get('title', ''))
            
            # Update info text
            info_text = f"Date: {apod_data.get('date', '')}\n"
            info_text += f"Copyright: {apod_data.get('copyright', 'Public Domain')}\n\n"
            info_text += f"Explanation: {apod_data.get('explanation', '')}"
            
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(1.0, info_text)
            
            # Update status
            self.status_label.config(text=f"APOD loaded successfully! ({apod_data.get('date', '')})")
            self.hide_loading()
            
        except Exception as e:
            self.handle_error(f"Error displaying image: {str(e)}")
    
    def handle_error(self, error_message):
        """Handle errors"""
        self.status_label.config(text=f"Error: {error_message}")
        self.hide_loading()
        
        # Show error message in image area
        for widget in self.image_frame.winfo_children():
            widget.destroy()
        
        error_label = ttk.Label(self.image_frame, text=f"{error_message}", 
                               font=("Arial", 12), foreground="red")
        error_label.grid(row=0, column=0)
    
    def load_today_apod(self):
        """Load today's APOD"""
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.load_apod()
    
    def load_specific_date(self):
        """Load APOD for specific date"""
        date_str = self.date_var.get().strip()
        if date_str:
            try:
                # Validate date format
                datetime.strptime(date_str, "%Y-%m-%d")
                self.load_apod(date=date_str)
            except ValueError:
                self.status_label.config(text="Invalid date format! Use YYYY-MM-DD")
        else:
            self.status_label.config(text="Please enter a date")
    
    def load_random_apod(self):
        """Load random APOD"""
        self.load_apod(random=True)
