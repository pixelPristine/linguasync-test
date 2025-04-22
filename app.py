# main_app/app.py
import requests

# Step 1: Upload input files (if needed) to shared/input/
# Or make sure they’re already there

# Step 2: Trigger Model A
resp1 = requests.post("http://localhost:5000/run")
print(resp1.json())

# Step 3: Trigger Model B and download final output
resp2 = requests.post("http://localhost:5001/run")
with open("final_video.mp4", "wb") as f:
    f.write(resp2.content)

print("Final video saved as final_video.mp4")
