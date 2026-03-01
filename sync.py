import os, time, ctypes, requests, subprocess, sys, json

def install_dependencies():
    for pkg in ["firebase-admin", "requests"]:
        try: __import__(pkg.replace('-', '_'))except ImportError:
            print(f"Installing {pkg}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

if __name__ == "__main__":
    install_dependencies()
    import firebase_admin
    from firebase_admin import credentials, firestore

    # 1. Handle Configuration (Auto-setup)
    CONFIG_FILE = "config.json"
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f: config = json.load(f)
    else:
        print("--- Walliesss First Time Setup ---")
        user_id = input("Paste your Sync ID from the Mobile App: ").strip()
        config = {"USER_ID": user_id}
        with open(CONFIG_FILE, 'w') as f: json.dump(config, f)

    # 2. Check for Firebase Key
    KEY_FILE = "serviceAccountKey.json"
    if not os.path.exists(KEY_FILE):
        print(f"\nERROR: '{KEY_FILE}' missing!")
        print("Please download it from Firebase Console and place it in this folder.")
        input("Press Enter to exit..."); sys.exit(1)

    # 3. Start Sync
    cred = credentials.Certificate(KEY_FILE)
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    
    print(f"Syncing for User: {config['USER_ID']}...")
    
    def on_snapshot(doc_snapshot, changes, read_time):
        for doc in doc_snapshot:
            url = doc.to_dict().get("laptopWallpaperUrl")
            if url:
                print("New Wallpaper! Applying...")
                img_data = requests.get(url).content
                with open("wallpaper.jpg", 'wb') as f: f.write(img_data)
                ctypes.windll.user32.SystemParametersInfoW(20, 0, os.path.abspath("wallpaper.jpg"), 3)

    db.collection("users").document(config['USER_ID']).on_snapshot(on_snapshot)
    while True:
        try: db.collection("users").document(config['USER_ID']).update({"lastSeenLaptop": firestore.SERVER_TIMESTAMP})
        except: pass
        time.sleep(60)
