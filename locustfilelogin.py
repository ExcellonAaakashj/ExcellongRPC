from locust import User, task, between
import grpc
from protos.auth import auth_service_pb2_grpc, login_request_pb2
from google.protobuf.wrappers_pb2 import StringValue, Int32Value
from locust.user.task import StopUser

class GrpcUser(User):
    
    wait_time = between(0.1, 0.1)
    execution_count = 0
    max_executions = 150  # Set the maximum number of executions
    
    def on_start(self):
        with open('D:\LocustgRPC\locustfile\cert\excelloncloud.crt', 'rb') as f:
            trusted_certs = f.read()
        credentials = grpc.ssl_channel_credentials(root_certificates=trusted_certs)
        self.channel = grpc.secure_channel('grpc-loadtst.excelloncloud.com:443', credentials)
        self.stub = auth_service_pb2_grpc.AuthServiceStub(self.channel)

    @task
    def login(self):
        if self.execution_count < self.max_executions:
            import time
            start_time = time.time()
            request = login_request_pb2.LoginRequest(
                UserName=StringValue(value='dms'),
                Password=StringValue(value='123'),
                ClientType=Int32Value(value=1)
            )
            try:
                response = self.stub.LogIn(request)
                total_time = int((time.time() - start_time) * 1000)
                if getattr(response, 'IsLogInSuccessful', None):
                    self.environment.events.request.fire(
                        request_type="gRPC",
                        name="LogIn",
                        response_time=total_time,
                        response_length=0,
                        response=response,
                        exception=None
                    )
                else:
                    self.environment.events.request.fire(
                        request_type="gRPC",
                        name="LogIn",
                        response_time=total_time,
                        response_length=0,
                        response=None,
                        exception=Exception("Login failed")
                    )
            except grpc.RpcError as e:
                total_time = int((time.time() - start_time) * 1000)
                self.environment.events.request.fire(
                    request_type="gRPC",
                    name="LogIn",
                    response_time=total_time,
                    response_length=0,
                    response=None,
                    exception=e
                )
            
            self.execution_count += 1
            
            # Stop after max executions
            if self.execution_count >= self.max_executions:
                self.stop(force=True)