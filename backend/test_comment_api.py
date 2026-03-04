import requests
import json

# 测试评论API
def test_comment_api():
    url = 'http://localhost:5002/api/comments'
    data = {
        'user_id': 1,
        'product_id': 1,
        'order_id': 1,
        'content': '测试评论',
        'rating': 5
    }
    
    print(f"Testing comment API with data: {data}")
    
    try:
        response = requests.post(url, json=data)
        print(f"Response status code: {response.status_code}")
        print(f"Response content: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    test_comment_api()
