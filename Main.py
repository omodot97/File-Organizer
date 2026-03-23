import tkinter as tk                                #Tkinter doesn't support drag and drop natively, so we will import tkinterdnd2
from tkinter import filedialog, ttk #ttk for progress bar
from tkinterdnd2 import DND_FILES, TkinterDnD #Enhanced Tkinter with drag and drop support
import os #For file operations
import shutil #For moving files
import json #For saving user preferences in the future

#-----------------Window Setup--------------------#
root = TkinterDnD.Tk()
root.title("File Organizer")
root.geometry("520x360")
root.configure(bg="#1e1e1e")

#------------------State-------------------------#
last_folder = None #Track last organized folder

#-----------------STATUS-------------#
status_var = tk.StringVar(value="Drag a folder or click Select")

tk.Label(
    root,
    textvariable=status_var,
    bg="#111",
    fg="#00ffaa",
    font=("Segoe UI", 13, "bold"),
    height=2
).pack(fill="x", padx=10, pady=10)

#--------------Progress-------------#
progress = ttk.Progressbar(root, length=400, mode="determinate")
progress.pack(pady=10)

#--------------------FILE TYPES--------------#
TYPES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".tiff", ".ico"],
    "Docs": [".pdf", ".docx", ".xlsx", ".pptx", ".txt", ".psd", ".ai", ".qif", ".csv", ".log", ".md"],
    "Videos": [".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv", ".mpeg"],
    "Audio": [".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg"],
    "Code": [".py", ".js", ".css", ".html", ".sql", ".java", ".cpp", ".c", ".cs", ".rb", ".php"],
    "Archives": [".zip", ".rar", ".tar", ".iso", ".7z", ".gz", ".bz2"],
    "Executables": [".exe", ".msi", ".bat", ".sh", ".apk", ".dmg"]
}

#-----------DUPLICATE HANDLER ----------------#
def get_unique_name(path):
    base, ext = os.path.splitext(path)
    counter = 1
    while os.path.exists(path):
        path = f"{base} ({counter}){ext}"
        counter += 1
    return path

#-----------------Organizer --------------
def organize(folder):
    global last_folder
    last_folder = folder #Update last organized folder

    undo_log_path = os.path.join(folder, "undo_log.json") #File to store undo information
    moves = [] #List to store move operations for undo functionality

    files = [f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))] #List of files in the selected folder

    progress["maximum"] = len(files) #Set progress bar maximum to total files
    progress["value"] = 0 #Reset progress bar

    for i, file in enumerate(files):
        full_path = os.path.join(folder, file)
        ext = os.path.splitext(file)[1].lower() #Get file extension
        
        for category, extensions in TYPES.items():
            if ext in extensions:
                target_dir = os.path.join(folder, category)
                os.makedirs(target_dir, exist_ok=True) #Create target directory if it doesn't exist

                destination = get_unique_name(os.path.join(target_dir, file)) #Get unique destination path to avoid overwriting
                shutil.move(full_path, destination)

                moves.append((destination, full_path)) #Store move operation for undo
                break

        #update progress bar + UI
        progress["value"] = i + 1
        status_var.set(f"Processing: {file}")
        root.update_idletasks()
    
    #Save undo log inside the selected folder
    with open(undo_log_path, "w") as f:
        json.dump(moves, f)

    status_var.set(f"Done! Moved {len(moves)} files.")

#---------------- Drop Handler -------------------#
def on_drop(event):
    folder = root.tk.splitlist(event.data)[0] #fix windows path
    if os.path.isdir(folder):
        organize(folder)

#---------------- Select Button -------------------#
def select_folder():
    folder = filedialog.askdirectory()
    if folder:
        organize(folder)

tk.Button(
    root,
    text="SELECT FOLDER",
    command=select_folder,
    font=("Segoe UI", 11, "bold"),
    bg= "#f39c12",
    fg="white",
    activebackground="#e67e22",
    padx=10,
    pady=8
).pack(pady=20)

#---------------Drag Area ----------------#
drop_label = tk.Label(
    root,
    text="📂 Drag & Drop Folder Here",
    bg="#2c2c2c",
    fg="#aaa",
    font=("Segoe UI", 11),
    width=40,
    height=5
)
drop_label.pack(pady=15)

drop_label.drop_target_register(DND_FILES) #Register drop target
drop_label.dnd_bind("<<Drop>>", on_drop) #Bind drop event to handler

#----------------- Undo Function------------------#
def undo_last():
    global last_folder

    if not last_folder:
        status_var.set("No previous operation")
        return
    
    undo_log_path = os.path.join(last_folder, "undo_log.json")

    if not os.path.exists(undo_log_path):
        status_var.set("Nothing to undo")
        return
    
    with open(undo_log_path, "r") as f: # Read undo log
        moves = json.load(f) #Load move operations from log

    for dest, original in reversed(moves): #Reverse moves to undo in correct order
        if os.path.exists(dest):
            os.makedirs(os.path.dirname(original), exist_ok=True) #Ensure original directory exists
            
            original = get_unique_name(original) #Get unique name for original location to avoid overwriting
            shutil.move(dest, original) #Move file back to original location

    os.remove(undo_log_path) #Remove undo log after undoing
    status_var.set("Undo Completed!")


tk.Button(
    root,
    text="UNDO LAST",
    command=undo_last,
    bg="#e74c3c",
    fg="white",
    font=("Segoe UI", 10, "bold")
).pack(pady=5)

#------------------- RUN ------------------#
root.mainloop()
    