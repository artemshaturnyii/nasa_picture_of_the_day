import tkinter as tk
from nasa_apod_viewer import NASAApodViewer

def main():
    """Main function"""
    # Creating root window
    root = tk.Tk()
    
    # Createing application
    app = NASAApodViewer(root)
    
    # Starting GUI event loop
    root.mainloop()

if __name__ == "__main__":
    main()
