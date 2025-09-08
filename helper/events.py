import time
from locust import events

def record_locust_request(name, request_type, func, *args, **kwargs):

    start_time = time.time()
    try:
        result = func(*args, **kwargs)
        total_time = int((time.time() - start_time) * 1000)

        events.request.fire(
            request_type=request_type,
            name=name,
            response_time=total_time,
            response_length=0,
            exception=None,
        )
        return result
    except Exception as e:
        total_time = int((time.time() - start_time) * 1000)
        events.request.fire(
            request_type=request_type,
            name=name,
            response_time=total_time,
            response_length=0,
            exception=e,
        )
        raise
