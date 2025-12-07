from gradio_client import Client, handle_file

def extract_predictions(result):
    if isinstance(result, tuple) and len(result) >= 2:
        result = result[1]
    if isinstance(result, dict) and "predictions" in result:
        return result["predictions"]
    if isinstance(result, list):
        return result
    return []

def request_detect(image_path, api_url, model):
    client = Client(api_url)
    try:
        result = client.predict(input_image=handle_file(image_path), api_name=model)
        return extract_predictions(result)
    except Exception as e:
        print("[ERROR] Gradio request failed:", e)
        return []

def request_detect_pair(before_path, after_path, api_url, model):
    print("DADANGGGGGG", before_path, after_path)
    client = Client(api_url)
    try:
        result = client.predict(
            pre_image=handle_file(before_path),
            post_image=handle_file(after_path),
            api_name=model
        )
        return extract_predictions(result)
    except Exception as e:
        print("[ERROR] Gradio request failed:", e)
        return []
