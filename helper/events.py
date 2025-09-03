import time
from locust import events

def record_locust_request(name, request_type, func, *args, **kwargs):
    """
    Wrapper for gRPC calls so Locust can record them.
    - name: friendly name for the request
    - request_type: e.g. "grpc"
    - func: actual gRPC client function
    """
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
