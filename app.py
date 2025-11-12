import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import sqlite3
import speech_recognition as sr
import threading
import re
import os
import subprocess
import sys
import time
import difflib
from datetime import datetime, timedelta

class SimpleBusInquiryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Voice controlled Transport Inquiry System")
        self.root.geometry("800x550")
        self.root.resizable(True, True)
        
        # Define colors - minimal palette
        self.colors = {
            'primary': '#2c3e50',       # Dark Blue Gray
            'secondary': '#7f8c8d',     # Gray
            'background': '#f9f9f9',    # Off White
            'text': '#34495e',          # Dark Gray
            'accent': '#3498db',        # Blue
            'success': '#2ecc71',       # Green
            'error': '#e74c3c',         # Red
            'warning': '#f39c12',       # Orange
            'light_gray': '#ecf0f1'     # Light Gray
        }
        
        # Configure the root window background
        self.root.configure(bg=self.colors['background'])
        
        # Check if database exists, create if not
        if not os.path.exists('transport.db'):
            from create_database import create_database
            create_database()
        
        # Initialize the recognizer
        try:
            self.recognizer = sr.Recognizer()
            # Adjust recognition parameters for better results
            self.recognizer.energy_threshold = 300  # Increased sensitivity
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.pause_threshold = 0.8  # Shorter pause detection
            self.mic_available = True
        except:
            self.mic_available = False
        
        # Voice recognition status
        self.is_listening = False
        
        # Store suggestions
        self.locations = self.get_all_locations()
        
        # Create UI components
        self.create_widgets()
        
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="15", style='Main.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Apply custom styles
        self.apply_custom_styles()
        
        # Title with better styling
        title_frame = ttk.Frame(main_frame, style='Title.TFrame')
        title_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = ttk.Label(title_frame, text="Voice controlled Transport Inquiry System", 
                               font=("Segoe UI", 20, "bold"), 
                               style='Title.TLabel')
        title_label.pack(side=tk.LEFT, pady=5)
        
        # Admin button (right aligned)
        admin_button = ttk.Button(title_frame, text="Admin Panel", 
                                style='Secondary.TButton', 
                                command=self.open_admin_panel)
        admin_button.pack(side=tk.RIGHT, padx=5)
        
        # Search frame with minimal styling
        search_frame = ttk.Frame(main_frame, style='Search.TFrame')
        search_frame.pack(fill=tk.X, pady=10, ipady=15)
        
        # From input with autocomplete
        from_frame = ttk.Frame(search_frame, style='Input.TFrame')
        from_frame.pack(side=tk.LEFT, padx=15)
        
        ttk.Label(from_frame, text="From:", font=("Segoe UI", 11), 
                style='Bold.TLabel').pack(side=tk.TOP, anchor=tk.W, pady=(0,5))
        
        self.from_entry = ttk.Entry(from_frame, width=20, font=("Segoe UI", 11), style='Modern.TEntry')
        self.from_entry.pack(side=tk.LEFT)
        self.from_entry.bind('<KeyRelease>', lambda e: self.show_suggestions(self.from_entry, self.from_suggestions))
        
        # From suggestions listbox (hidden initially)
        self.from_suggestions = tk.Listbox(from_frame, height=5, width=20, font=("Segoe UI", 10),
                                         bg='white', fg=self.colors['text'],
                                         selectbackground=self.colors['accent'],
                                         selectforeground='white')
        self.from_suggestions.bind('<<ListboxSelect>>', 
                                 lambda e: self.use_suggestion(self.from_suggestions, self.from_entry))
        
        # To input with autocomplete
        to_frame = ttk.Frame(search_frame, style='Input.TFrame')
        to_frame.pack(side=tk.LEFT, padx=15)
        
        ttk.Label(to_frame, text="To:", font=("Segoe UI", 11), 
                style='Bold.TLabel').pack(side=tk.TOP, anchor=tk.W, pady=(0,5))
        
        self.to_entry = ttk.Entry(to_frame, width=20, font=("Segoe UI", 11), style='Modern.TEntry')
        self.to_entry.pack(side=tk.LEFT)
        self.to_entry.bind('<KeyRelease>', lambda e: self.show_suggestions(self.to_entry, self.to_suggestions))
        
        # To suggestions listbox (hidden initially)
        self.to_suggestions = tk.Listbox(to_frame, height=5, width=20, font=("Segoe UI", 10),
                                       bg='white', fg=self.colors['text'],
                                       selectbackground=self.colors['accent'],
                                       selectforeground='white')
        self.to_suggestions.bind('<<ListboxSelect>>', 
                               lambda e: self.use_suggestion(self.to_suggestions, self.to_entry))
        
        # Button frame
        btn_frame = ttk.Frame(search_frame, style='Buttons.TFrame')
        btn_frame.pack(side=tk.LEFT, padx=15)
        
        # Search Button
        search_button = ttk.Button(btn_frame, text="Find Routes", style='Primary.TButton',
                                 command=self.search_routes)
        search_button.pack(side=tk.TOP, pady=3, fill=tk.X)
        
        # Clear button
        clear_button = ttk.Button(btn_frame, text="Clear", style='Secondary.TButton',
                                command=self.clear_fields)
        clear_button.pack(side=tk.TOP, pady=3, fill=tk.X)
        
        # Show All Routes Button
        all_routes_button = ttk.Button(btn_frame, text="All Routes", style='Info.TButton',
                                     command=self.show_all_routes)
        all_routes_button.pack(side=tk.TOP, pady=3, fill=tk.X)
        
        # Voice input if available
        if self.mic_available:
            # Voice status frame
            voice_frame = ttk.Frame(main_frame, style='Voice.TFrame')
            voice_frame.pack(fill=tk.X, pady=5)
            
            # Create a Canvas for animated microphone icon
            self.mic_canvas = tk.Canvas(voice_frame, width=30, height=30, 
                                      bg=self.colors['background'], 
                                      highlightthickness=0)
            self.mic_canvas.pack(side=tk.LEFT, padx=5)
            
            # Draw initial microphone icon
            self.draw_mic_icon(active=False)
            
            # Voice button
            self.voice_button = ttk.Button(voice_frame, text="Voice Search", 
                                         style='Voice.TButton',
                                         command=self.toggle_voice_input)
            self.voice_button.pack(side=tk.LEFT, padx=5)
            
            # Status label for voice feedback
            self.voice_status = ttk.Label(voice_frame, text="Click 'Voice Search' to speak your query", 
                                        font=("Segoe UI", 10, "italic"),
                                        style='Status.TLabel')
            self.voice_status.pack(side=tk.LEFT, padx=10)
        
        # Results area with enhanced styling
        results_frame = ttk.LabelFrame(main_frame, text="Results", style='Results.TLabelframe')
        results_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Create a canvas to wrap the results for better scrolling experience
        results_canvas = tk.Canvas(results_frame, bg=self.colors['background'], highlightthickness=0)
        results_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Add a scrollbar that works with the canvas
        results_scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=results_canvas.yview)
        results_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        results_canvas.configure(yscrollcommand=results_scrollbar.set)
        
        # Create a frame inside the canvas to hold the results content
        self.results_content_frame = ttk.Frame(results_canvas, style='Results.TFrame')
        results_canvas_window = results_canvas.create_window((0, 0), window=self.results_content_frame, anchor=tk.NW)
        
        # Configure the canvas to resize with the frame
        def configure_results_canvas(event):
            results_canvas.configure(scrollregion=results_canvas.bbox("all"))
            # Also resize the window width to match the canvas
            results_canvas.itemconfig(results_canvas_window, width=event.width)
            
        self.results_content_frame.bind('<Configure>', configure_results_canvas)
        results_canvas.bind('<Configure>', lambda e: results_canvas.itemconfig(results_canvas_window, width=e.width))
        
        # Also bind mousewheel for scrolling
        results_canvas.bind_all("<MouseWheel>", lambda e: results_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
        # Create the results text widget inside the content frame
        self.response_text = scrolledtext.ScrolledText(self.results_content_frame, wrap=tk.WORD, 
                                                     width=80, height=18, 
                                                     font=("Segoe UI", 11),
                                                     bg='white',
                                                     fg=self.colors['text'])
        self.response_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.response_text.config(state=tk.DISABLED)
        
        # Add custom text tags for formatting
        self.response_text.tag_configure("heading", font=("Segoe UI", 14, "bold"), foreground=self.colors['primary'])
        self.response_text.tag_configure("subheading", font=("Segoe UI", 12, "bold"), foreground=self.colors['accent'])
        self.response_text.tag_configure("highlight", foreground=self.colors['accent'], font=("Segoe UI", 11, "bold"))
        self.response_text.tag_configure("important", foreground=self.colors['primary'], font=("Segoe UI", 12, "bold"))
        self.response_text.tag_configure("regular", foreground=self.colors['text'])
        self.response_text.tag_configure("time", foreground=self.colors['success'], font=("Segoe UI", 11, "bold"))
        self.response_text.tag_configure("route_number", foreground="#ff9800", font=("Segoe UI", 12, "bold"))
        self.response_text.tag_configure("fare", foreground=self.colors['success'])
        self.response_text.tag_configure("section_title", foreground=self.colors['secondary'], font=("Segoe UI", 11, "italic"))
        self.response_text.tag_configure("distance", foreground="#607d8b", font=("Segoe UI", 11))
        self.response_text.tag_configure("stop_number", foreground="#795548", font=("Segoe UI", 11, "bold"))
        self.response_text.tag_configure("separator", foreground=self.colors['light_gray'])
        
        # Default message
        self.display_response("Enter source and destination to find bus routes or click 'All Routes' to see all available routes.")
    
    def draw_mic_icon(self, active=False, level=0):
        """Draw microphone icon on canvas, animated when active"""
        self.mic_canvas.delete("all")
        
        # Colors based on state
        if active:
            # Pulse between accent color and a brighter version when active
            if level > 2:
                color = self.colors['accent']
            else:
                color = '#4dabf7'  # Brighter blue for pulsing effect
        else:
            color = self.colors['text']
        
        # Base of microphone
        self.mic_canvas.create_rectangle(12, 22, 18, 25, fill=color, outline=color)
        self.mic_canvas.create_rectangle(10, 25, 20, 28, fill=color, outline=color)
        
        # Stem
        self.mic_canvas.create_rectangle(14, 8, 16, 22, fill=color, outline=color)
        
        # Microphone head
        if active:
            # Dynamic radius based on sound level (1-5)
            radius = 8 + min(level, 5)
            self.mic_canvas.create_oval(15-radius, 8, 15+radius, 8+(radius*2), 
                                      outline=color, width=2)
            
            # Add sound waves when active
            wave_spacing = 3
            for i in range(1, 3 + (level // 2)):
                wave_radius = radius + (i * wave_spacing)
                # Draw partial arc on each side to represent sound waves
                # Left side wave
                self.mic_canvas.create_arc(
                    15-wave_radius, 8, 
                    15-(wave_radius-wave_spacing), 8+(wave_radius*2),
                    start=90, extent=180, style="arc", outline=color, width=1
                )
                # Right side wave
                self.mic_canvas.create_arc(
                    15+(wave_radius-wave_spacing), 8, 
                    15+wave_radius, 8+(wave_radius*2),
                    start=270, extent=180, style="arc", outline=color, width=1
                )
        else:
            self.mic_canvas.create_oval(7, 8, 23, 22, outline=color, width=2)
    
    def toggle_voice_input(self):
        """Toggle voice input on/off"""
        if self.is_listening:
            # Stop listening
            self.is_listening = False
            self.voice_button.config(text="Voice Search")
            self.voice_status.config(text="Voice search stopped")
            self.draw_mic_icon(active=False)
        else:
            # Start listening with visual feedback
            self.is_listening = True
            self.voice_button.config(text="Stop Listening")
            self.voice_status.config(text="Listening... Speak your query")
            
            # Add animated pulsing effect to the button when active
            self.pulse_button(self.voice_button)
            
            # Start listening in a thread
            threading.Thread(target=self.listen_for_speech, daemon=True).start()
    
    def pulse_button(self, button, count=0):
        """Create a subtle pulsing effect for the voice button"""
        if not self.is_listening:
            # Stop pulsing when not listening
            return
            
        colors = ['#3498db', '#2980b9']  # Alternate between two shades of blue
        button.configure(style='Voice.TButton')
        
        # Update after 300ms
        self.root.after(300, lambda: self.pulse_button(button, (count + 1) % 2))
    
    def listen_for_speech(self):
        """Listen for speech in a background thread with enhanced visual feedback"""
        try:
            with sr.Microphone() as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Animation for listening indicator
                animation_counter = 0
                
                while self.is_listening:
                    try:
                        # Update animation while waiting for speech
                        animation_counter = (animation_counter + 1) % 10
                        self.root.after(100, lambda c=animation_counter: 
                                      self.draw_mic_icon(active=True, level=c % 5))
                        
                        # Listen for audio with a timeout
                        self.voice_status.config(text="Listening... Speak your query")
                        audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=10)
                        
                        # Process the audio
                        self.voice_status.config(text="Processing speech...")
                        
                        # Try multiple recognition approaches to improve accuracy
                        try:
                            # Try Google with alternatives and confidence
                            try:
                                # Request alternative options to improve accuracy
                                results = self.recognizer.recognize_google(audio, show_all=True)
                                
                                if results and 'alternative' in results:
                                    # Sort by confidence if available
                                    alternatives = results['alternative']
                                    alternatives.sort(key=lambda x: x.get('confidence', 0), reverse=True)
                                    
                                    # Use the highest confidence alternative
                                    text = alternatives[0]['transcript']
                                    confidence = alternatives[0].get('confidence', None)
                                    
                                    # If confidence is low, also try the second alternative
                                    if confidence and confidence < 0.7 and len(alternatives) > 1:
                                        text2 = alternatives[1]['transcript']
                                        conf2 = alternatives[1].get('confidence', 0)
                                        
                                        # Process with both alternatives
                                        self.process_voice_alternatives([
                                            (text, confidence),
                                            (text2, conf2)
                                        ])
                                        success = True
                                    else:
                                        # Process with one high-confidence result
                                        self.process_voice_query(text, confidence)
                                        success = True
                                else:
                                    # Fallback to regular recognition
                                    text = self.recognizer.recognize_google(audio)
                                    self.process_voice_query(text)
                                    success = True
                            except:
                                # Regular recognition without alternatives
                                text = self.recognizer.recognize_google(audio)
                                self.process_voice_query(text)
                                success = True
                        except:
                            try:
                                # Fallback to another recognition service
                                text = self.recognizer.recognize_sphinx(audio)
                                self.process_voice_query(text, 0.6)  # Lower confidence for fallback
                                success = True
                            except:
                                raise sr.UnknownValueError("Speech unrecognized")
                        
                        # Turn off listening after successful processing
                        self.is_listening = False
                        self.voice_button.config(text="Voice Search")
                        self.draw_mic_icon(active=False)
                        break
                        
                    except sr.WaitTimeoutError:
                        # Just continue the loop for animation
                        pass
                    except sr.UnknownValueError:
                        self.voice_status.config(text="Could not understand audio. Please try again.")
                        time.sleep(2)  # Show message for 2 seconds
                    except sr.RequestError:
                        self.voice_status.config(text="Could not request results from speech recognition service")
                        self.is_listening = False
                        self.voice_button.config(text="Voice Search")
                        self.draw_mic_icon(active=False)
                        break
        except Exception as e:
            self.voice_status.config(text=f"Error: {str(e)}")
            self.is_listening = False
            self.voice_button.config(text="Voice Search")
            self.draw_mic_icon(active=False)
    
    def process_voice_alternatives(self, alternatives):
        """Process multiple voice recognition alternatives to improve accuracy"""
        # Log the alternatives
        alt_text = " | ".join([f"{text} ({int(conf*100)}%)" for text, conf in alternatives])
        self.voice_status.config(text=f"Alternatives: {alt_text}")
        
        # First, try to get routes by using locations from all alternatives
        all_possible_locations = []
        
        for text, _ in alternatives:
            # Try to extract locations from each alternative
            for pattern in [
                r'from\s+(\w+(?:\s+\w+)*)\s+to\s+(\w+(?:\s+\w+)*)',
                r'(\w+(?:\s+\w+)*)\s+to\s+(\w+(?:\s+\w+)*)',
                r'(\w+(?:\s+\w+)*)\s+(?:and|2|too)\s+(\w+(?:\s+\w+)*)'
            ]:
                match = re.search(pattern, text.lower())
                if match:
                    from_loc = self.find_best_location_match(match.group(1).strip())
                    to_loc = self.find_best_location_match(match.group(2).strip())
                    all_possible_locations.append((from_loc, to_loc))
        
        # If we found matches, use the first one
        if all_possible_locations:
            from_loc, to_loc = all_possible_locations[0]
            
            self.from_entry.delete(0, tk.END)
            self.from_entry.insert(0, from_loc)
            
            self.to_entry.delete(0, tk.END)
            self.to_entry.insert(0, to_loc)
            
            self.voice_status.config(text=f"Using: {from_loc} to {to_loc}")
            self.search_routes()
            return
            
        # If no pattern matches worked, try extracting individual locations
        # Use the highest confidence alternative for this
        text = alternatives[0][0]
        extracted = self.extract_possible_locations(text)
        
        if len(extracted) >= 2:
            self.from_entry.delete(0, tk.END)
            self.from_entry.insert(0, extracted[0])
            
            self.to_entry.delete(0, tk.END)
            self.to_entry.insert(0, extracted[1])
            
            self.voice_status.config(text=f"Using: {extracted[0]} to {extracted[1]}")
            self.search_routes()
        else:
            # Try the second alternative if available
            if len(alternatives) > 1:
                text2 = alternatives[1][0]
                extracted2 = self.extract_possible_locations(text2)
                
                if len(extracted2) >= 2:
                    self.from_entry.delete(0, tk.END)
                    self.from_entry.insert(0, extracted2[0])
                    
                    self.to_entry.delete(0, tk.END)
                    self.to_entry.insert(0, extracted2[1])
                    
                    self.voice_status.config(text=f"Using: {extracted2[0]} to {extracted2[1]}")
                    self.search_routes()
                    return
            
            # If all failed, show error
            self.display_response(
                f"I heard: '{text}'\n\n"
                f"I couldn't understand your query. Please try saying something like:\n"
                f"• 'from Connaught Place to Nehru Place'\n"
                f"• 'Dwarka to Janakpuri'\n"
                f"• 'Route from Saket to AIIMS'"
            )
    
    def process_voice_query(self, query, confidence=None):
        """Process a voice query with improved location matching"""
        # Show what was heard in the status with confidence if available
        confidence_str = f" (Confidence: {int(confidence*100)}%)" if confidence else ""
        self.voice_status.config(text=f"I heard: {query}{confidence_str}")
        
        # Try multiple patterns to extract from and to locations
        patterns = [
            r'from\s+(\w+(?:\s+\w+)*)\s+to\s+(\w+(?:\s+\w+)*)',  # Standard "from X to Y"
            r'(\w+(?:\s+\w+)*)\s+to\s+(\w+(?:\s+\w+)*)',         # Just "X to Y"
            r'(\w+(?:\s+\w+)*)\s+(?:and|2|too)\s+(\w+(?:\s+\w+)*)' # X and Y or X 2 Y
        ]
        
        from_loc = None
        to_loc = None
        
        # Try each pattern
        for pattern in patterns:
            match = re.search(pattern, query.lower())
            if match:
                from_loc = match.group(1).strip()
                to_loc = match.group(2).strip()
                break
        
        if from_loc and to_loc:
            # Find closest matches in our location database
            from_match = self.find_best_location_match(from_loc)
            to_match = self.find_best_location_match(to_loc)
            
            # Update entry fields with best matches
            self.from_entry.delete(0, tk.END)
            self.from_entry.insert(0, from_match)
            
            self.to_entry.delete(0, tk.END)
            self.to_entry.insert(0, to_match)
            
            # Show what we understood
            self.voice_status.config(text=f"Searching route from {from_match} to {to_match}")
            
            # Search for routes
            self.search_routes()
        else:
            # Try to extract any location names and suggest them
            possible_locations = self.extract_possible_locations(query)
            
            if len(possible_locations) >= 2:
                # If we found at least two locations, use the first two
                self.from_entry.delete(0, tk.END)
                self.from_entry.insert(0, possible_locations[0])
                
                self.to_entry.delete(0, tk.END)
                self.to_entry.insert(0, possible_locations[1])
                
                self.voice_status.config(text=f"Using {possible_locations[0]} to {possible_locations[1]}")
                self.search_routes()
            else:
                # Not enough information
                self.display_response(
                    f"I heard: '{query}'\n\n"
                    f"I couldn't understand your query. Please try saying something like:\n"
                    f"• 'from Connaught Place to Nehru Place'\n"
                    f"• 'Dwarka to Janakpuri'\n"
                    f"• 'Route from Saket to AIIMS'"
                )
    
    def find_best_location_match(self, spoken_location, threshold=0.6):
        """Find the best match for a spoken location name"""
        if not spoken_location or not self.locations:
            return spoken_location
            
        # First, try direct substring match (most reliable)
        for location in self.locations:
            if spoken_location.lower() in location.lower():
                return location
                
        # If no substring match, try difflib for fuzzy matching
        matches = difflib.get_close_matches(
            spoken_location.lower(), 
            [loc.lower() for loc in self.locations], 
            n=1,  # Get only best match
            cutoff=threshold
        )
            
        if matches:
            # Find the original case of the matched location
            match_index = [loc.lower() for loc in self.locations].index(matches[0])
            return self.locations[match_index]
            
        # If still no match, try each word individually
        words = spoken_location.lower().split()
        for word in words:
            if len(word) > 3:  # Only consider words longer than 3 chars
                for location in self.locations:
                    if word in location.lower():
                        return location
        
        # If all fails, return original input
        return spoken_location
        
    def extract_possible_locations(self, query):
        """Extract possible location names from query based on our location database"""
        found_locations = []
        
        # Convert query to lowercase for matching
        query_lower = query.lower()
        
        # Check each location in our database
        for location in self.locations:
            # If the location name appears in the query, add it
            if location.lower() in query_lower:
                found_locations.append(location)
        
        # If we didn't find exact matches, try individual words
        if not found_locations:
            words = query_lower.split()
            for word in words:
                if len(word) > 3:  # Only consider words longer than 3 chars
                    matches = difflib.get_close_matches(
                        word, 
                        [loc.lower() for loc in self.locations], 
                        n=2,
                        cutoff=0.7
                    )
                    
                    if matches:
                        for match in matches:
                            # Find the original case of the matched location
                            match_index = [loc.lower() for loc in self.locations].index(match)
                            found_locations.append(self.locations[match_index])
        
        # Return unique results
        return list(dict.fromkeys(found_locations))
    
    def apply_custom_styles(self):
        style = ttk.Style()
        
        # Try to set a modern theme
        try:
            style.theme_use('clam')
        except:
            pass
        
        # Configure frame styles
        style.configure('Main.TFrame', background=self.colors['background'])
        style.configure('Title.TFrame', background=self.colors['background'])
        style.configure('Search.TFrame', background=self.colors['background'])
        style.configure('Input.TFrame', background=self.colors['background'])
        style.configure('Buttons.TFrame', background=self.colors['background'])
        style.configure('Voice.TFrame', background=self.colors['background'])
        style.configure('Results.TFrame', background=self.colors['background'])
        
        # Configure label styles
        style.configure('Title.TLabel', 
                      background=self.colors['background'],
                      foreground=self.colors['primary'])
        
        style.configure('Bold.TLabel', 
                      background=self.colors['background'],
                      font=('Segoe UI', 11, 'bold'))
        
        style.configure('Status.TLabel', 
                      background=self.colors['background'],
                      foreground=self.colors['accent'])
        
        # Configure button styles - more minimal
        style.configure('Primary.TButton', 
                      font=('Segoe UI', 11))
        
        style.map('Primary.TButton',
                background=[('active', self.colors['light_gray'])])
        
        style.configure('Secondary.TButton', 
                      font=('Segoe UI', 11))
        
        style.map('Secondary.TButton',
                background=[('active', self.colors['light_gray'])])
        
        style.configure('Info.TButton', 
                      font=('Segoe UI', 11))
        
        style.map('Info.TButton',
                background=[('active', self.colors['light_gray'])])
        
        style.configure('Voice.TButton', 
                      font=('Segoe UI', 11))
        
        style.map('Voice.TButton',
                background=[('active', self.colors['light_gray'])])
                
        # Add a new accent button style
        style.configure('Accent.TButton', 
                      font=('Segoe UI', 11, 'bold'),
                      foreground=self.colors['accent'])
        
        style.map('Accent.TButton',
                foreground=[('active', self.colors['primary'])])
        
        # Results area
        style.configure('Results.TLabelframe', 
                      background=self.colors['background'],
                      font=('Segoe UI', 12, 'bold'))
        
        style.configure('Results.TLabelframe.Label', 
                      background=self.colors['background'],
                      foreground=self.colors['primary'],
                      font=('Segoe UI', 12, 'bold'))
        
        # Try to configure entry style if supported by theme
        try:
            style.configure('Modern.TEntry', 
                          font=('Segoe UI', 11),
                          fieldbackground='white')
        except:
            pass
    
    def get_all_locations(self):
        """Get all location names from the database for auto-suggestions"""
        conn = sqlite3.connect('transport.db')
        cursor = conn.cursor()
        
        # Get all unique locations from start_point and end_point
        cursor.execute('''
        SELECT DISTINCT start_point FROM bus_routes
        UNION
        SELECT DISTINCT end_point FROM bus_routes
        UNION
        SELECT DISTINCT stop_name FROM bus_stoppages
        ''')
        
        locations = [row[0] for row in cursor.fetchall()]
        conn.close()
        return locations
    
    def show_suggestions(self, entry_widget, suggestion_listbox):
        """Show auto-suggestions based on current entry text"""
        typed = entry_widget.get().strip().lower()
        
        # Hide the listbox if empty
        if not typed:
            suggestion_listbox.place_forget()
            return
        
        # Find matching locations
        matches = []
        for location in self.locations:
            if typed.lower() in location.lower():
                matches.append(location)
        
        # Update and show the suggestion listbox
        suggestion_listbox.delete(0, tk.END)
        for match in matches[:6]:  # Limit to top 6 matches
            suggestion_listbox.insert(tk.END, match)
        
        # Only show if we have matches
        if matches:
            # Position the listbox below the entry
            x = entry_widget.winfo_x()
            y = entry_widget.winfo_y() + entry_widget.winfo_height()
            parent = entry_widget.master
            suggestion_listbox.place(x=x, y=y, in_=parent)
        else:
            suggestion_listbox.place_forget()
    
    def use_suggestion(self, listbox, entry):
        """Use the selected suggestion from the listbox"""
        if listbox.curselection():
            selected = listbox.get(listbox.curselection())
            entry.delete(0, tk.END)
            entry.insert(0, selected)
            listbox.place_forget()
    
    def voice_input(self):
        """Handle voice input"""
        if not self.mic_available:
            messagebox.showinfo("Not Available", "Microphone is not available")
            return
            
        self.display_response("Listening... Please speak your query (e.g., 'from Connaught Place to Nehru Place')")
        
        try:
            with sr.Microphone() as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                text = self.recognizer.recognize_google(audio)
                
                # Try to extract from and to locations
                from_to_pattern = r'from\s+(\w+(?:\s+\w+)*)\s+to\s+(\w+(?:\s+\w+)*)'
                
                match = re.search(from_to_pattern, text.lower())
                if match:
                    from_loc = match.group(1).strip()
                    to_loc = match.group(2).strip()
                    
                    self.from_entry.delete(0, tk.END)
                    self.from_entry.insert(0, from_loc)
                    
                    self.to_entry.delete(0, tk.END)
                    self.to_entry.insert(0, to_loc)
                    
                    self.search_routes()
                else:
                    self.display_response(f"I heard: '{text}'\nI couldn't understand your query. Please try saying something like 'from X to Y'")
                
        except sr.WaitTimeoutError:
            self.display_response("No speech detected. Please try again.")
        except sr.UnknownValueError:
            self.display_response("Could not understand audio. Please try again.")
        except sr.RequestError:
            self.display_response("Could not request results. Check your internet connection.")
        except Exception as e:
            self.display_response(f"Error: {str(e)}")
    
    def clear_fields(self):
        """Clear all input fields and results"""
        self.from_entry.delete(0, tk.END)
        self.to_entry.delete(0, tk.END)
        self.display_response("Enter source and destination to find bus routes or click 'All Routes' to see all available routes.")
    
    def open_admin_panel(self):
        """Open the admin panel with password authentication"""
        # Create password dialog
        auth_window = tk.Toplevel(self.root)
        auth_window.title("Admin Authentication")
        auth_window.geometry("350x200")  # Increased from 300x150
        auth_window.resizable(False, False)
        auth_window.transient(self.root)
        auth_window.grab_set()  # Make window modal
        
        # Set window position centered on parent
        auth_window.update_idletasks()
        parent_x = self.root.winfo_x()
        parent_y = self.root.winfo_y()
        parent_width = self.root.winfo_width()
        parent_height = self.root.winfo_height()
        
        width = 350  # Increased from 300
        height = 200  # Increased from 150
        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2
        auth_window.geometry(f"{width}x{height}+{x}+{y}")
        
        # Style
        auth_window.configure(bg=self.colors['background'])
        
        # Title
        tk.Label(auth_window, 
                text="Admin Authentication", 
                font=("Segoe UI", 14, "bold"),  # Increased font size
                bg=self.colors['background'],
                fg=self.colors['primary']).pack(pady=(20, 15))  # Increased padding
        
        # Entry frame
        entry_frame = tk.Frame(auth_window, bg=self.colors['background'])
        entry_frame.pack(pady=10)  # Increased padding
        
        tk.Label(entry_frame, 
                text="Password:", 
                font=("Segoe UI", 11),  # Increased font size
                bg=self.colors['background'],
                fg=self.colors['text']).grid(row=0, column=0, padx=10, pady=5, sticky=tk.W)  # Increased padding
        
        password_entry = ttk.Entry(entry_frame, width=22)  # Increased width
        password_entry.grid(row=0, column=1, padx=10, pady=5)  # Increased padding
        password_entry.focus_set()
        password_entry.config(show="*")
        
        # Error message label (initially empty)
        error_label = tk.Label(auth_window, 
                              text="", 
                              font=("Segoe UI", 10),  # Increased font size
                              bg=self.colors['background'],
                              fg=self.colors['error'])
        error_label.pack(pady=5)  # Increased padding
        
        # Function to check password
        def check_password():
            # Simple hard-coded password - in a real app, use a more secure approach
            if password_entry.get() == "admin123":
                auth_window.destroy()
                # Launch admin panel
                try:
                    subprocess.Popen([sys.executable, 'admin_panel.py'])
                except Exception as e:
                    messagebox.showerror("Error", f"Could not open admin panel: {str(e)}")
            else:
                error_label.config(text="Invalid password. Please try again.")
                password_entry.delete(0, tk.END)
                password_entry.focus_set()
        
        # Buttons frame
        button_frame = tk.Frame(auth_window, bg=self.colors['background'])
        button_frame.pack(pady=15)  # Increased padding
        
        ttk.Button(button_frame, 
                  text="Login", 
                  style='Primary.TButton',
                  width=10,  # Added explicit width
                  command=check_password).pack(side=tk.LEFT, padx=10)  # Increased padding
        
        ttk.Button(button_frame, 
                  text="Cancel", 
                  style='Secondary.TButton',
                  width=10,  # Added explicit width
                  command=auth_window.destroy).pack(side=tk.LEFT, padx=10)  # Increased padding
        
        # Bind Enter key to login
        password_entry.bind("<Return>", lambda event: check_password())
    
    def generate_schedule(self, frequency):
        """Generate a schedule of bus timings based on frequency"""
        schedules = []
        now = datetime.now()
        start_time = now.replace(hour=6, minute=0, second=0, microsecond=0)  # Buses start at 6 AM
        
        if "every" in frequency.lower() and "min" in frequency.lower():
            # Parse frequency like "every 15 min"
            try:
                minutes = int(re.search(r'every\s+(\d+)', frequency.lower()).group(1))
                # Generate schedule for the next 12 hours
                current_time = start_time
                end_time = start_time + timedelta(hours=15)  # Service until 9 PM
                
                while current_time <= end_time:
                    schedules.append(current_time.strftime("%H:%M"))
                    current_time += timedelta(minutes=minutes)
                
            except (AttributeError, ValueError):
                # Default schedule if parsing fails
                schedules = ["06:00", "07:00", "08:00", "09:00", "10:00", "12:00", 
                           "14:00", "16:00", "18:00", "20:00"]
        
        elif "hourly" in frequency.lower():
            # Hourly schedule
            for hour in range(6, 22):  # 6 AM to 9 PM
                schedules.append(f"{hour:02d}:00")
        
        else:
            # Default schedule
            schedules = ["06:00", "07:00", "08:00", "09:00", "10:00", "12:00", 
                       "14:00", "16:00", "18:00", "20:00"]
            
        return schedules
    
    def search_routes(self):
        from_loc = self.from_entry.get().strip()
        to_loc = self.to_entry.get().strip()
        
        if not from_loc or not to_loc:
            self.display_response("Please enter both starting point and destination.")
            return
        
        # Find routes between the locations
        conn = sqlite3.connect('transport.db')
        cursor = conn.cursor()
        
        # Search for routes
        cursor.execute('''
        SELECT * FROM bus_routes 
        WHERE (start_point LIKE ? OR start_point LIKE ?) 
          AND (end_point LIKE ? OR end_point LIKE ?)
        ''', (f'%{from_loc}%', f'%{from_loc}%', f'%{to_loc}%', f'%{to_loc}%'))
        
        routes = cursor.fetchall()
        
        if routes:
            # Sort by time by default
            routes.sort(key=lambda x: x[6])  # Sort by total_time
            
            # Clear and prepare response text
            self.response_text.config(state=tk.NORMAL)
            self.response_text.delete(1.0, tk.END)
            
            # Header with improved styling
            self.response_text.insert(tk.END, f"Bus Routes from {from_loc} to {to_loc}\n", "heading")
            self.response_text.insert(tk.END, f"Found {len(routes)} routes\n", "regular")
            self.response_text.insert(tk.END, "▔"*50 + "\n\n", "separator")  # Unicode separator line
            
            for i, route in enumerate(routes):
                route_id = route[0]
                
                # Create a visual route card with better formatting
                if i == 0:  # First route is the best
                    self.response_text.insert(tk.END, "★ RECOMMENDED ROUTE ★\n", "important")
                
                # Route number with icon
                self.response_text.insert(tk.END, f"🚌 Route ", "regular")
                self.response_text.insert(tk.END, f"{route[1]}", "route_number")
                self.response_text.insert(tk.END, "\n", "regular")
                
                # Route path with arrow symbol
                self.response_text.insert(tk.END, f"{route[2]} ", "highlight")
                self.response_text.insert(tk.END, "→ ", "regular")
                self.response_text.insert(tk.END, f"{route[3]}\n", "highlight")
                
                # Route details in an organized format
                self.response_text.insert(tk.END, f"⏱️ Travel Time: ", "section_title")
                self.response_text.insert(tk.END, f"{route[6]} minutes\n", "regular")
                
                self.response_text.insert(tk.END, f"💰 Fare: ", "section_title")
                self.response_text.insert(tk.END, f"₹{route[5]:.2f}\n", "fare")
                
                self.response_text.insert(tk.END, f"🔄 Frequency: ", "section_title")
                self.response_text.insert(tk.END, f"{route[4]}\n", "regular")
                
                self.response_text.insert(tk.END, f"📏 Distance: ", "section_title")
                self.response_text.insert(tk.END, f"{route[7]} km\n", "distance")
                
                # Generate bus timing schedule
                schedules = self.generate_schedule(route[4])
                
                # Show bus schedules (departure times) with clock icon
                self.response_text.insert(tk.END, "\n🕒 Departure Times: \n", "subheading")
                
                # Format departure times in a grid-like pattern (up to 5 per line)
                departure_times = []
                for idx, time_str in enumerate(schedules[:15]):  # Show first 15 times
                    departure_times.append(time_str)
                    if (idx + 1) % 5 == 0 or idx == len(schedules[:15]) - 1:
                        self.response_text.insert(tk.END, "  " + "  ".join(departure_times) + "\n", "time")
                        departure_times = []
                
                if len(schedules) > 15:
                    self.response_text.insert(tk.END, f"  ... and {len(schedules)-15} more\n", "regular")
                
                # Get stoppages for this route
                cursor.execute('''
                SELECT * FROM bus_stoppages 
                WHERE route_id = ? 
                ORDER BY stop_number
                ''', (route_id,))
                
                stoppages = cursor.fetchall()
                
                # Show stoppages with estimated arrival times and better formatting
                self.response_text.insert(tk.END, "\n📍 Stops with Estimated Times:\n", "subheading")
                
                # Get current time for sample calculations
                now = datetime.now()
                next_departure = None
                
                # Find the next departure time
                for time_str in schedules:
                    departure_time = datetime.strptime(time_str, "%H:%M").replace(
                        year=now.year, month=now.month, day=now.day)
                    if departure_time > now:
                        next_departure = departure_time
                        break
                
                # If no future departures today, use the first one
                if next_departure is None and schedules:
                    next_departure = datetime.strptime(schedules[0], "%H:%M").replace(
                        year=now.year, month=now.month, day=now.day)
                
                # Display stoppages with estimated arrival times in a cleaner format
                for stop in stoppages:
                    stop_name = stop[3]
                    time_from_start = stop[4]  # minutes from start
                    
                    # Stop number with styling
                    self.response_text.insert(tk.END, f"  {stop[2]}. ", "stop_number")
                    
                    # Stop name
                    self.response_text.insert(tk.END, f"{stop_name} ", "regular")
                    
                    if next_departure:
                        # Calculate estimated arrival time at this stop
                        arrival_time = next_departure + timedelta(minutes=time_from_start)
                        arrival_str = arrival_time.strftime("%H:%M")
                        self.response_text.insert(tk.END, f"(ETA: {arrival_str})\n", "time")
                    else:
                        self.response_text.insert(tk.END, f"({time_from_start} min)\n", "regular")
                
                # Visual separator between routes
                if i < len(routes) - 1:  # Don't add after the last route
                    self.response_text.insert(tk.END, "\n" + "▂"*50 + "\n\n", "separator")
                
            self.response_text.config(state=tk.DISABLED)
            self.response_text.see(1.0)  # Scroll to top
        else:
            # Try fuzzy matching for better suggestions
            suggested_from = self.find_closest_match(from_loc, self.locations)
            suggested_to = self.find_closest_match(to_loc, self.locations)
            
            # Format the response for no routes with better styling
            self.response_text.config(state=tk.NORMAL)
            self.response_text.delete(1.0, tk.END)
            
            self.response_text.insert(tk.END, "No routes found\n", "heading")
            self.response_text.insert(tk.END, "▔"*30 + "\n\n", "separator")
            self.response_text.insert(tk.END, f"😕 No direct bus routes found from {from_loc} to {to_loc}.\n\n", "regular")
            
            if suggested_from != from_loc or suggested_to != to_loc:
                self.response_text.insert(tk.END, "Did you mean:\n", "subheading")
                if suggested_from != from_loc:
                    self.response_text.insert(tk.END, "• From: ", "regular")
                    self.response_text.insert(tk.END, f"{suggested_from}\n", "highlight")
                if suggested_to != to_loc:
                    self.response_text.insert(tk.END, "• To: ", "regular")
                    self.response_text.insert(tk.END, f"{suggested_to}\n", "highlight")
                self.response_text.insert(tk.END, "\n", "regular")
            
            self.response_text.insert(tk.END, "💡 Suggestions:\n", "subheading")
            self.response_text.insert(tk.END, "• Check spelling of locations\n", "regular")
            self.response_text.insert(tk.END, "• Try nearby landmarks\n", "regular")
            self.response_text.insert(tk.END, "• Search with different stop names\n", "regular")
            
            # Add a try again button directly in the results
            self.response_text.insert(tk.END, "\nIf you meant to search from ", "regular")
            self.response_text.insert(tk.END, suggested_from, "highlight")
            self.response_text.insert(tk.END, " to ", "regular")
            self.response_text.insert(tk.END, suggested_to, "highlight")
            self.response_text.insert(tk.END, ", click Try Suggestion below.\n\n", "regular")
            
            # Create a button in the results to try the suggestion
            try_frame = ttk.Frame(self.results_content_frame)
            try_frame.pack(fill=tk.X, pady=10)
            
            def try_suggestion():
                self.from_entry.delete(0, tk.END)
                self.from_entry.insert(0, suggested_from)
                self.to_entry.delete(0, tk.END)
                self.to_entry.insert(0, suggested_to)
                self.search_routes()
            
            ttk.Button(try_frame, text="Try Suggestion", style="Accent.TButton", 
                      command=try_suggestion).pack(side=tk.LEFT, padx=5)
            
            self.response_text.config(state=tk.DISABLED)
        
        conn.close()
    
    def find_closest_match(self, input_str, options, threshold=3):
        """Find the closest match to the input string among the options"""
        if not input_str or not options:
            return input_str
            
        # First try substring match (most reliable)
        for option in options:
            if input_str.lower() in option.lower():
                return option
        
        # Try difflib for fuzzy matching
        matches = difflib.get_close_matches(
            input_str.lower(), 
            [opt.lower() for opt in options], 
            n=1,
            cutoff=0.6
        )
        
        if matches:
            # Find the original case
            match_index = [opt.lower() for opt in options].index(matches[0])
            return options[match_index]
        
        return input_str  # Return original if no match
    
    def show_all_routes(self):
        conn = sqlite3.connect('transport.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM bus_routes ORDER BY route_number')
        routes = cursor.fetchall()
        
        # Clear and prepare response text
        self.response_text.config(state=tk.NORMAL)
        self.response_text.delete(1.0, tk.END)
        
        # Header with improved styling
        self.response_text.insert(tk.END, "All Delhi Bus Routes\n", "heading")
        self.response_text.insert(tk.END, "▔"*30 + "\n\n", "separator")
        self.response_text.insert(tk.END, f"Showing {len(routes)} available routes\n\n", "regular")
        
        for i, route in enumerate(routes):
            route_id = route[0]
            
            # Route number with icon
            self.response_text.insert(tk.END, f"🚌 Route ", "regular")
            self.response_text.insert(tk.END, f"{route[1]}", "route_number")
            self.response_text.insert(tk.END, "\n", "regular")
            
            # Route path with arrow symbol
            self.response_text.insert(tk.END, f"{route[2]} ", "highlight")
            self.response_text.insert(tk.END, "→ ", "regular")
            self.response_text.insert(tk.END, f"{route[3]}\n", "highlight")
            
            # Route details in an organized format
            self.response_text.insert(tk.END, f"⏱️ Travel Time: ", "section_title")
            self.response_text.insert(tk.END, f"{route[6]} minutes\n", "regular")
            
            self.response_text.insert(tk.END, f"💰 Fare: ", "section_title")
            self.response_text.insert(tk.END, f"₹{route[5]:.2f}\n", "fare")
            
            self.response_text.insert(tk.END, f"🔄 Frequency: ", "section_title")
            self.response_text.insert(tk.END, f"{route[4]}\n", "regular")
            
            self.response_text.insert(tk.END, f"📏 Distance: ", "section_title")
            self.response_text.insert(tk.END, f"{route[7]} km\n", "distance")
            
            # Generate bus timing schedule
            schedules = self.generate_schedule(route[4])
            
            # Show bus schedules (departure times) with clock icon
            self.response_text.insert(tk.END, "\n🕒 Departure Times: \n", "subheading")
            
            # Format departure times in a grid-like pattern (up to 5 per line)
            departure_times = []
            for idx, time_str in enumerate(schedules[:15]):  # Show first 15 times
                departure_times.append(time_str)
                if (idx + 1) % 5 == 0 or idx == len(schedules[:15]) - 1:
                    self.response_text.insert(tk.END, "  " + "  ".join(departure_times) + "\n", "time")
                    departure_times = []
            
            if len(schedules) > 15:
                self.response_text.insert(tk.END, f"  ... and {len(schedules)-15} more\n", "regular")
            
            # Get stoppages for this route
            cursor.execute('''
            SELECT * FROM bus_stoppages 
            WHERE route_id = ? 
            ORDER BY stop_number
            ''', (route_id,))
            
            stoppages = cursor.fetchall()
            
            # Show stoppages with better formatting
            self.response_text.insert(tk.END, "\n📍 Stops:\n", "subheading")
            
            # Display stoppages in a cleaner format
            for stop in stoppages:
                # Stop number and name
                self.response_text.insert(tk.END, f"  {stop[2]}. ", "stop_number")
                self.response_text.insert(tk.END, f"{stop[3]} ", "regular")
                self.response_text.insert(tk.END, f"({stop[4]} min)\n", "regular")
            
            # Visual separator between routes
            if i < len(routes) - 1:  # Don't add after the last route
                self.response_text.insert(tk.END, "\n" + "▂"*50 + "\n\n", "separator")
        
        self.response_text.config(state=tk.DISABLED)
        self.response_text.see(1.0)  # Scroll to top
        conn.close()
    
    def display_response(self, text):
        """Display simple text response"""
        self.response_text.config(state=tk.NORMAL)
        self.response_text.delete(1.0, tk.END)
        self.response_text.insert(tk.END, text)
        self.response_text.config(state=tk.DISABLED)
        self.response_text.see(1.0)


if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleBusInquiryApp(root)
    root.mainloop() 