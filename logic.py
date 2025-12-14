import json
import time
import requests
import base64
from PIL import Image
from io import BytesIO
class FusionBrainAPI:

    def __init__(self, url, api_key, secret_key):
        self.URL = url
        self.AUTH_HEADERS = {
            'X-Key': f'Key {api_key}',
            'X-Secret': f'Secret {secret_key}',
        }

    def get_pipeline(self):
        response = requests.get(self.URL + 'key/api/v1/pipelines', headers=self.AUTH_HEADERS)
        data = response.json()
        return data[0]['id']

    def generate(self, prompt, pipeline, images=1, width=1024, height=1024):
        params = {
            "type": "GENERATE",
            "numImages": images,
            "width": width,
            "height": height,
            "generateParams": {
                "query": f"{prompt}"
            }
        }

        data = {
            'pipeline_id': (None, pipeline),
            'params': (None, json.dumps(params), 'application/json')
        }
        response = requests.post(self.URL + 'key/api/v1/pipeline/run', headers=self.AUTH_HEADERS, files=data)
        data = response.json()
        return data['uuid']

    def check_generation(self, request_id, attempts=10, delay=10):
        while attempts > 0:
            response = requests.get(self.URL + 'key/api/v1/pipeline/status/' + request_id, headers=self.AUTH_HEADERS)
            data = response.json()
            if data['status'] == 'DONE':
                return data['result']['files']

            attempts -= 1
            time.sleep(delay)


if __name__ == '__main__':
    api = FusionBrainAPI('https://api-key.fusionbrain.ai/', 'F3D63347F8BED648F1549016AFE78DE0', '78113036B75C7D8C10BF985F1A7C3033')
    pipeline_id = api.get_pipeline()
    uuid = api.generate("a red orb with a black shiny visor shaped like pointy sunglasses, eyes on the visor that are just glowing white half-circles, a tan underside, a bird's beak and 2 pointy sharp feathers on its head", pipeline_id)
    files = api.check_generation(uuid)[0]

    # Декодируем строку Base64 в бинарные данные
    decoded_data = base64.b64decode(files)

    # Создаем объект изображения с помощью PIL
    image = Image.open(BytesIO(decoded_data))

    # Отображаем изображение (опционально)
    image.show()
    image.save("decoded_image.jpg")  # сохранение изображения на диск
