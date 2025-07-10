#!/usr/bin/env python3
import requests

# 测试新API密钥
headers = {
    "Authorization": "Bearer ragflow-VkZjlhYWRhNWQyYTExZjBhNzI5MDZmNj",
    "Content-Type": "application/json"
}

url = "http://host.docker.internal:80/api/v1/chats"

try:
    response = requests.get(url, headers=headers, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}") 