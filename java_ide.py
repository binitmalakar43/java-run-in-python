#!/usr/bin/env python3
"""
Java IDE/Runner - A rudimentary Python application for editing, compiling, and running Java code.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import subprocess
import tempfile
import os
import sys
from pathlib import Path
import platform
import shutil


class JavaIDE:
    def __init__(self, root):
        self.root = root
        self.root.title("Java IDE/Runner")
        self.root.geometry("900x700")
        
        # Temporary file tracking
        self.temp_dir: str = ""
        self.java_file_path = None
        self.class_file_path = None
        self.class_name = None
        
        self.setup_ui()
        self.create_temp_directory()
    
    def setup_ui(self):
        """Set up the user interface components."""
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=tk.W+tk.E+tk.N+tk.S)
        
        # Configure grid weights for resizing
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Title label
        title_label = ttk.Label(main_frame, text="Java Code Editor", font=("Arial", 14, "bold"))
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # Code input area
        code_label = ttk.Label(main_frame, text="Enter Java Code:")
        code_label.grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        
        self.code_text = scrolledtext.ScrolledText(
            main_frame, 
            wrap=tk.WORD, 
            width=80, 
            height=15,
            font=("Consolas", 11)
        )
        self.code_text.grid(row=1, column=0, sticky=tk.W+tk.E+tk.N+tk.S, pady=(0, 10))
        
        # Load default Java template
        self.load_default_template()
        
        # Control buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, pady=10)
        
        self.compile_button = ttk.Button(
            button_frame, 
            text="Compile (javac)", 
            command=self.compile_java
        )
        self.compile_button.pack(side=tk.LEFT, padx=5)
        
        self.run_button = ttk.Button(
            button_frame, 
            text="Run (java)", 
            command=self.run_java,
            state=tk.DISABLED
        )
        self.run_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_button = ttk.Button(
            button_frame,
            text="Clear Output",
            command=self.clear_output
        )
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        self.check_java_button = ttk.Button(
            button_frame,
            text="Check Java Installation",
            command=self.check_java_installation
        )
        self.check_java_button.pack(side=tk.LEFT, padx=5)
        
        # Output area
        output_label = ttk.Label(main_frame, text="Output & Errors:")
        output_label.grid(row=3, column=0, sticky=tk.W, pady=(0, 5))
        
        self.output_text = scrolledtext.ScrolledText(
            main_frame,
            wrap=tk.WORD,
            width=80,
            height=10,
            font=("Consolas", 10),
            bg="#f5f5f5"
        )
        self.output_text.grid(row=3, column=0, sticky=tk.W+tk.E+tk.N+tk.S)
        
        # Status bar
        self.status_label = ttk.Label(
            main_frame, 
            text="Ready", 
            relief=tk.SUNKEN, 
            anchor=tk.W
        )
        self.status_label.grid(row=4, column=0, sticky=tk.W+tk.E, pady=(10, 0))
    
    def load_default_template(self):
        """Load a default Java template into the code editor."""
        default_code = """public class Main {
    public static void main(String[] args) {
        System.out.println("Hello, World!");
    }
}"""
        self.code_text.delete(1.0, tk.END)
        self.code_text.insert(1.0, default_code)
    
    def create_temp_directory(self):
        """Create a temporary directory for Java files."""
        try:
            self.temp_dir = tempfile.mkdtemp(prefix="java_ide_")
            self.update_status(f"Temporary directory: {self.temp_dir}")
        except Exception as e:
            self.show_error(f"Failed to create temporary directory: {e}")
    
    def extract_class_name(self, code):
        """Extract the main class name from Java code."""
        lines = code.split('\n')
        for line in lines:
            line = line.strip()
            if 'public class' in line:
                parts = line.split()
                try:
                    class_idx = parts.index('class')
                    if class_idx + 1 < len(parts):
                        class_name = parts[class_idx + 1]
                        # Remove any trailing brackets or semicolons
                        class_name = class_name.split('{')[0].split(';')[0].strip()
                        return class_name
                except (ValueError, IndexError):
                    continue
        return None
    
    def save_to_temp_file(self, code):
        """Save Java code to a temporary .java file."""
        try:
            # Extract class name from code
            self.class_name = self.extract_class_name(code)
            
            if not self.class_name:
                self.show_error("Could not find a public class declaration in the code.")
                return False
            
            # Create Java file path
            self.java_file_path = os.path.join(self.temp_dir, f"{self.class_name}.java")
            
            # Write code to file
            with open(self.java_file_path, 'w', encoding='utf-8') as f:
                f.write(code)
            
            self.update_status(f"Code saved to: {self.java_file_path}")
            return True
            
        except Exception as e:
            self.show_error(f"Failed to save Java file: {e}")
            return False
    
    def compile_java(self):
        """Compile Java code using javac."""
        code = self.code_text.get(1.0, tk.END).strip()
        
        if not code:
            self.show_error("No code to compile!")
            return
        
        # Save code to temporary file
        if not self.save_to_temp_file(code):
            return
        
        # Clear previous output
        self.output_text.delete(1.0, tk.END)
        self.append_output(f"Compiling {self.class_name}.java...\n")
        self.append_output("-" * 60 + "\n")
        
        try:
            # Run javac compiler
            if not self.java_file_path:
                raise FileNotFoundError("Java file path is not set")
                
            result = subprocess.run(
                ['javac', str(self.java_file_path)],
                capture_output=True,
                text=True,
                cwd=self.temp_dir,
                timeout=30
            )
            
            # Display compilation results
            if result.returncode == 0:
                self.append_output("Compilation successful!\n")
                self.class_file_path = os.path.join(self.temp_dir, f"{self.class_name}.class")
                self.run_button.config(state=tk.NORMAL)
                self.update_status("Compilation successful - Ready to run")
            else:
                self.append_output("Compilation errors:\n")
                self.append_output(result.stderr, error=True)
                self.run_button.config(state=tk.DISABLED)
                self.update_status("Compilation failed")
                
        except FileNotFoundError:
            self.append_output("Error: javac not found!\n", error=True)
            self.append_output("Please ensure Java JDK is installed and javac is in your PATH.\n", error=True)
            self.append_output("\n")
            self.append_output("TROUBLESHOOTING:\n", error=True)
            self.append_output("Click 'Check Java Installation' button to diagnose the issue.\n", error=True)
            self.append_output("Or manually check:\n", error=True)
            self.append_output("1. Open Command Prompt/PowerShell\n", error=True)
            self.append_output("2. Run: javac -version\n", error=True)
            self.append_output("3. If not found, install Java JDK from oracle.com or adoptium.net\n", error=True)
            self.append_output("4. Add Java bin directory to your PATH environment variable\n", error=True)
            self.update_status("javac not found")
        except subprocess.TimeoutExpired:
            self.append_output("Error: Compilation timed out after 30 seconds.\n", error=True)
            self.update_status("Compilation timed out")
        except Exception as e:
            self.append_output(f"Error during compilation: {e}\n", error=True)
            self.update_status(f"Compilation error: {e}")
    
    def run_java(self):
        """Execute the compiled Java class using java."""
        if not self.class_name:
            self.show_error("No compiled class to run!")
            return
        
        if not os.path.exists(os.path.join(self.temp_dir, f"{self.class_name}.class")):
            self.show_error("Class file not found! Please compile first.")
            return
        
        # Clear output and show run status
        self.output_text.delete(1.0, tk.END)
        self.append_output(f"Running {self.class_name}...\n")
        self.append_output("-" * 60 + "\n")
        
        try:
            # Run java command
            result = subprocess.run(
                ['java', '-cp', self.temp_dir, self.class_name],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Display execution results
            if result.stdout:
                self.append_output("Standard Output:\n")
                self.append_output(result.stdout)
            
            if result.stderr:
                self.append_output("\nStandard Error:\n", error=True)
                self.append_output(result.stderr, error=True)
            
            if result.returncode != 0:
                self.append_output(f"\nProcess exited with code: {result.returncode}\n", error=True)
                self.update_status(f"Execution completed with exit code {result.returncode}")
            else:
                self.update_status("Execution completed successfully")
                
        except FileNotFoundError:
            self.append_output("Error: java not found!\n", error=True)
            self.append_output("Please ensure Java Runtime is installed and java is in your PATH.\n", error=True)
            self.append_output("\n")
            self.append_output("TROUBLESHOOTING:\n", error=True)
            self.append_output("Click 'Check Java Installation' button to diagnose the issue.\n", error=True)
            self.update_status("java not found")
        except subprocess.TimeoutExpired:
            self.append_output("Error: Execution timed out after 30 seconds.\n", error=True)
            self.update_status("Execution timed out")
        except Exception as e:
            self.append_output(f"Error during execution: {e}\n", error=True)
            self.update_status(f"Execution error: {e}")
    
    def append_output(self, text, error=False):
        """Append text to the output area."""
        self.output_text.insert(tk.END, text)
        if error:
            # Tag for error styling (optional - can be configured)
            self.output_text.tag_add("error", f"end-{len(text)}c", tk.END)
            self.output_text.tag_config("error", foreground="red")
        self.output_text.see(tk.END)
        self.root.update()
    
    def clear_output(self):
        """Clear the output area."""
        self.output_text.delete(1.0, tk.END)
        self.update_status("Output cleared")
    
    def update_status(self, message):
        """Update the status bar."""
        self.status_label.config(text=message)
        self.root.update()
    
    def find_java_executable(self, executable_name='javac'):
        """Try to find Java executable in common locations."""
        found_paths = []
        
        # Check if executable is in PATH
        javac_path = shutil.which(executable_name)
        if javac_path:
            found_paths.append(javac_path)
        
        # Check common Windows installation locations
        if platform.system() == 'Windows':
            common_paths = [
                os.path.join(os.environ.get('ProgramFiles', 'C:\\Program Files'), 'Java'),
                os.path.join(os.environ.get('ProgramFiles(x86)', 'C:\\Program Files (x86)'), 'Java'),
                os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs', 'Java'),
            ]
            
            for java_base in common_paths:
                if os.path.exists(java_base):
                    for item in os.listdir(java_base):
                        javac_candidate = os.path.join(java_base, item, 'bin', f'{executable_name}.exe')
                        if os.path.exists(javac_candidate):
                            found_paths.append(javac_candidate)
        
        return found_paths
    
    def check_java_installation(self):
        """Check Java installation and provide diagnostic information."""
        self.output_text.delete(1.0, tk.END)
        self.append_output("Checking Java Installation...\n")
        self.append_output("=" * 60 + "\n\n")
        
        # Check javac
        javac_paths = self.find_java_executable('javac')
        self.append_output("Checking for 'javac' (Java Compiler):\n")
        
        # Check if javac is in PATH
        javac_in_path = shutil.which('javac') is not None
        
        if javac_paths:
            if javac_in_path:
                self.append_output(f"  ✓ Found javac in PATH at: {javac_paths[0]}\n")
            else:
                self.append_output(f"  ⚠ Found javac (NOT in PATH) at: {javac_paths[0]}\n", error=True)
                self.append_output("  This path needs to be added to your PATH environment variable.\n", error=True)
            
            if len(javac_paths) > 1:
                self.append_output(f"  Additional locations found: {len(javac_paths) - 1}\n")
            # Try to get version
            try:
                result = subprocess.run(
                    [javac_paths[0], '-version'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.stderr:
                    self.append_output(f"  Version: {result.stderr.strip()}\n")
            except Exception as e:
                self.append_output(f"  (Could not get version: {e})\n")
        else:
            self.append_output("  ✗ javac NOT FOUND\n", error=True)
            self.append_output("  Searched PATH and common Windows installation locations.\n", error=True)
        
        self.append_output("\n")
        
        # Check java
        java_paths = self.find_java_executable('java')
        self.append_output("Checking for 'java' (Java Runtime):\n")
        
        # Check if java is in PATH
        java_in_path = shutil.which('java') is not None
        
        if java_paths:
            if java_in_path:
                self.append_output(f"  ✓ Found java in PATH at: {java_paths[0]}\n")
            else:
                self.append_output(f"  ⚠ Found java (NOT in PATH) at: {java_paths[0]}\n", error=True)
                self.append_output("  This path needs to be added to your PATH environment variable.\n", error=True)
            
            if len(java_paths) > 1:
                self.append_output(f"  Additional locations found: {len(java_paths) - 1}\n")
            # Try to get version
            try:
                result = subprocess.run(
                    [java_paths[0], '-version'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.stderr:
                    version_lines = result.stderr.strip().split('\n')
                    if version_lines:
                        self.append_output(f"  Version: {version_lines[0]}\n")
            except Exception as e:
                self.append_output(f"  (Could not get version: {e})\n")
        else:
            self.append_output("  ✗ java NOT FOUND\n", error=True)
            self.append_output("  Searched PATH and common Windows installation locations.\n", error=True)
        
        self.append_output("\n" + "=" * 60 + "\n")
        
        # Provide troubleshooting advice
        if not javac_paths:
            self.append_output("\nTROUBLESHOOTING:\n", error=True)
            self.append_output("\nJava JDK is not installed or not found.\n\n", error=True)
            self.append_output("To fix this on Windows:\n", error=True)
            self.append_output("1. Download and install Java JDK from:\n", error=True)
            self.append_output("   https://www.oracle.com/java/technologies/downloads/\n", error=True)
            self.append_output("   OR\n", error=True)
            self.append_output("   https://adoptium.net/\n\n", error=True)
            self.append_output("2. After installation, add Java to your PATH:\n", error=True)
            self.append_output("   - Find your Java installation (usually in\n", error=True)
            self.append_output("     C:\\Program Files\\Java\\jdk-XX\\bin)\n", error=True)
            self.append_output("   - Add this path to your system PATH environment variable\n\n", error=True)
            self.append_output("3. Restart your computer or terminal after modifying PATH\n", error=True)
        elif not javac_in_path:
            self.append_output("\nTROUBLESHOOTING:\n", error=True)
            self.append_output(f"\nJava JDK is installed but NOT in PATH.\n", error=True)
            self.append_output(f"Add the following directory to your PATH:\n", error=True)
            if javac_paths:
                bin_dir = os.path.dirname(javac_paths[0])
                self.append_output(f"  {bin_dir}\n", error=True)
            self.append_output("\nHow to add to PATH:\n", error=True)
            self.append_output("1. Press Win + X and select 'System'\n", error=True)
            self.append_output("2. Click 'Advanced system settings'\n", error=True)
            self.append_output("3. Click 'Environment Variables'\n", error=True)
            self.append_output("4. Under 'System variables', find and select 'Path', then click 'Edit'\n", error=True)
            self.append_output("5. Click 'New' and add the bin directory path\n", error=True)
            self.append_output("6. Click 'OK' on all dialogs\n", error=True)
            self.append_output("7. Restart this application or your terminal\n", error=True)
        
        self.update_status("Java installation check completed")
    
    def show_error(self, message):
        """Show an error message dialog."""
        messagebox.showerror("Error", message)
    
    def cleanup(self):
        """Clean up temporary files and directories."""
        try:
            if self.temp_dir and os.path.exists(self.temp_dir):
                import shutil
                shutil.rmtree(self.temp_dir)
        except Exception as e:
            print(f"Warning: Failed to cleanup temporary directory: {e}")
    
    def on_closing(self):
        """Handle window closing event."""
        self.cleanup()
        self.root.destroy()


def main():
    """Main entry point for the application."""
    root = tk.Tk()
    app = JavaIDE(root)
    
    # Handle window closing
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # Run the application
    root.mainloop()


if __name__ == "__main__":
    main()

