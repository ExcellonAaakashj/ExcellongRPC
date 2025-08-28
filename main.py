
import grpc
from protos.auth import auth_service_pb2_grpc, login_request_pb2
from google.protobuf.wrappers_pb2 import StringValue, Int64Value, Int32Value

def main():
    # Create a secure channel
    with open('certs/excelloncloud.crt', 'rb') as f:
        trusted_certs = f.read()
    credentials = grpc.ssl_channel_credentials(root_certificates=trusted_certs)
    channel = grpc.secure_channel('grpc-loadtst.excelloncloud.com:443', credentials)
    stub = auth_service_pb2_grpc.AuthServiceStub(channel)

    # Prepare login request using wrapped types
    request = login_request_pb2.LoginRequest(
        UserName=StringValue(value='dms'),
        Password=StringValue(value='123'),
        ClientType=Int32Value(value=1)
    )

    # Call LogIn method
    try:
        response = stub.LogIn(request)
        print('Login response:')
        print('IsLogInSuccessful:', getattr(response, 'IsLogInSuccessful', None))
        print('AuthenticationToken:', getattr(response, 'AuthenticationToken', None))
    except grpc.RpcError as e:
        print(f'Login failed: {e.code()} - {e.details()}')

if __name__ == '__main__':
    main()
