import json
import urllib.request
import urllib.parse
import os

class ComfyClient:
    def __init__(self, server_address="127.0.0.1:8188"):
        self.server_address = server_address

    def queue_prompt(self, prompt):
        p = {"prompt": prompt}
        data = json.dumps(p).encode('utf-8')
        req = urllib.request.Request(f"http://{self.server_address}/prompt", data=data)
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))

    def get_history(self, prompt_id):
        with urllib.request.urlopen(f"http://{self.server_address}/history/{prompt_id}") as response:
            return json.loads(response.read().decode('utf-8'))

    def get_image(self, filename, subfolder, folder_type):
        data = {"filename": filename, "subfolder": subfolder, "type": folder_type}
        url_values = urllib.parse.urlencode(data)
        with urllib.request.urlopen(f"http://{self.server_address}/view?{url_values}") as response:
            return response.read()

    def load_workflow(self, workflow_path):
        with open(workflow_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def generate_image(self, workflow, original_image_name, style_prompt, furniture_prompt=""):
        import random
        # Randomize seed for every request to ensure unique results
        seed = random.randint(1, 1125899906842624)
        if "3" in workflow:
            workflow["3"]["inputs"]["seed"] = seed

        # Inject style prompt (CLIPTextEncode - Positive)
        if "6" in workflow:
            furniture_str = f" with {furniture_prompt}," if furniture_prompt else ""
            workflow["6"]["inputs"]["text"] = f"architecture photography of a {style_prompt} living room{furniture_str} masterpiece, highly detailed interior design, sharp focus, 8k"
        
        # Inject master negative prompt (CLIPTextEncode - Negative)
        if "7" in workflow:
            workflow["7"]["inputs"]["text"] = "text, watermark, logo, signature, letters, words, messy, blurry, low quality, distorted architecture, bad perspective"

        # Inject image filename (LoadImage)
        if "10" in workflow:
            workflow["10"]["inputs"]["image"] = original_image_name
            
        prompt_response = self.queue_prompt(workflow)
        return prompt_response.get("prompt_id")






