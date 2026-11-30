from .prompt_guard import scan

def execute(request):
    return scan(request['items'],request.get('review_threshold',0.5),request.get('block_threshold',0.8))
