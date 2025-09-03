import grpc
from protos.auth import auth_service_pb2_grpc, login_request_pb2
from protos.navigation import navigation_service_pb2_grpc, navigation_request_pb2
from protos.action import action_service_pb2, action_service_pb2_grpc
from google.protobuf.wrappers_pb2 import StringValue, Int32Value, Int64Value
from protos.enums import entity_type_names_pb2 as Types_names
from google.protobuf.json_format import MessageToDict, MessageToJson
from protos.action import action_set_property_pb2 as set_property
from protos.action import action_request_pb2 as action_request
from protos.base import custom_object_pb2 as base
from protos.action import action_set_property_pb2_grpc
from google.protobuf.timestamp_pb2 import Timestamp
from protos.enums import server_action_type_pb2 as ActionTypes

class ExcellonClient:
    def __init__(self, server_url, cert_path):
        # Load certificate and create secure channel
        with open(cert_path, 'rb') as f:
            trusted_certs = f.read()
        credentials = grpc.ssl_channel_credentials(root_certificates=trusted_certs)
        self.channel = grpc.secure_channel(server_url, credentials)

        # Initialize stubs
        self.auth_stub = auth_service_pb2_grpc.AuthServiceStub(self.channel)
        self.entity_stub = navigation_service_pb2_grpc.NavigationServiceStub(self.channel)
        self.action_stub = action_service_pb2_grpc.ActionServiceStub(self.channel)

        # To store login details
        self.auth_token = None
        self.profile_key = None
        self.subscription_id = None

    def _unwrap(self, wrapper):
        """Return the inner .value of a google.protobuf wrapper (or None)."""
        try:
            return getattr(wrapper, "value", None) if wrapper is not None else None
        except Exception:
            return None    

    def login(self,):
        """Performs login and stores tokens"""
        request = login_request_pb2.LoginRequest(
            UserName=StringValue(value="dms"),
            Password=StringValue(value="123"),
            ClientType=Int32Value(value=1)
        )
        try:
            response = self.auth_stub.LogIn(request)
            if getattr(response, 'IsLogInSuccessful', False):
                self.auth_token = getattr(response.AuthenticationToken, "value" ,None)
                self.profile_key = getattr(response.ProfileManagerKey, "value", None)
                self.subscription_id = getattr(response.SubscriptionID, "value", None)
                return True
            return False
        except grpc.RpcError:
            return False

    def get_entity(self):
        """Fetch entity using login values"""
        if not self.auth_token:
            raise Exception("You must login first before calling get_entity")

        request = navigation_request_pb2.EntityRequest(
            EntityType=Types_names.LeadDocument,
            EntityID=0,
            CompanyID=2,
            EntityViewID=1928,
            IsArchive=False,
            ArchiveDbStoreType=Int32Value(value=0),
            AuthenticationToken=StringValue(value=self.auth_token),
            ManagerKey=StringValue(value=self.profile_key),
            RequestKey=StringValue(value=self.subscription_id),
            ClientType=Int32Value(value=1),
            UserAgent=StringValue(value="0"),
        )

        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.profile_key)),
                    ("x-capability", "primary")
                    ]

        try:
            response = self.entity_stub.Navigate(request, metadata=metadata)
            
            
            # Try to extract EntityKey from EntityDataMap (common in this API)
            self.Guid_key = None
            entity_data_map = getattr(response, "EntityDataMap", None)
            if entity_data_map:
                for idx, item in enumerate(entity_data_map):
                    candidate = getattr(item, "EntityKey", None)
                    if candidate is None:
                        continue

                    # If candidate is a wrapper message with .value
                    extracted = None
                    try:
                        extracted = getattr(candidate, "value", None)
                    except Exception:
                        extracted = None

                    # If not a wrapper, it might already be a primitive (string)
                    if not extracted and isinstance(candidate, str):
                        extracted = candidate

                    if extracted:
                        self.Guid_key = extracted
                        break

            # fallback to other known locations
            if not self.Guid_key:
                # top-level EntityKey wrapper
                self.Guid_key = self._unwrap(getattr(response, "EntityKey", None))
            if not self.Guid_key and hasattr(response, "Entity"):
                # nested Entity.EntityKey wrapper
                self.Guid_key = self._unwrap(getattr(response.Entity, "EntityKey", None))

            # manager/auth tokens (wrappers)
            self.manager_key = self._unwrap(getattr(response, "ManagerKey", None))
            
            # Only print the extracted values
            #print("Extracted EntityKey:", self.Guid_key)
            #print("Extracted ManagerKey:", self.manager_key)
            
            return response
        except grpc.RpcError:
            return None
        
    def companyid_action(self):
        request = action_request.ActionRequest(
        ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
        SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument,
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="CompanyID"),
            PropertyValue=base.CustomObject(
                Type=StringValue(value="System.Int64"),
                ValueInt64=Int64Value(value=2)
            )
        )
    )
    
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("companyId_action_setproperty", MessageToJson(response))
            return response
           
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None
    
    def branchid_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument,
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="BranchID"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.Int64"),
            ValueInt64=Int64Value(value=10))
             )     
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            #print("branchid_action",  response)
            print("BranchId_SetProperty_Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None
        
    def enquiry_channel_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument,
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="EnquiryChannel"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.Int64"),
            ValueInt64=Int64Value(value=2))
        )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None

    def lead_type_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument,
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="LeadType"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.Int16"),
            ValueInt32=Int32Value(value=2))
            )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("LeadType_SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None

    def recorded_by_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument, 
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="RecordedContactID"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.Int64"),
            ValueInt64=Int64Value(value=1))
            )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None
        
    def recorded_date_action(self):
        timestamp = Timestamp()
        timestamp.FromJsonString("2025-09-02T00:00:00Z")

        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument,  
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="RecordedDate"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.DateTime"),
            ValueDateTime=timestamp)
        )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None
    
    def salesperson_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument,
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="OwnerContactID"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.Int64"),
            ValueInt64=Int64Value(value=4))
            )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None
        
    def firstname_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument,  
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="FirstName"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.string"),
            ValueString=StringValue(value="Aakash"))
            )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None

    def lastname_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument, 
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="LastName"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.string"),
            ValueString=StringValue(value="Test"))
            )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None    

    def gender_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument, 
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="Gender"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.Int64"),
            ValueInt64=Int64Value(value=1))
           )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None

    def mobile_number_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument, 
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="Mobile"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.string"),
            ValueString=StringValue(value="7391008976"))
            )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None
        
    def addressline1_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument,
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="AddressLine1"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.string"),
            ValueString=StringValue(value="Excellon Tower"))
            )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None

    def zip_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadDocument, 
            Guid=StringValue(value=self.Guid_key),
            PropertyName=StringValue(value="Zip"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.string"),
            ValueString=StringValue(value="440022"))
           )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None

    def model_selection_action(self):
        request =action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
            EntityType=Types_names.LeadLine,  
            Guid=StringValue(value="00000000-0000-0000-0000-000000000000"),
            PropertyName=StringValue(value="ItemCode"),
            PropertyValue=base.CustomObject(
            Type=StringValue(value="System.string"),
            ValueString=StringValue(value="00DH49")),
            ParentGuid=StringValue(value=self.Guid_key),
            RelationName=StringValue(value="LeadLines")
            )
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None

    def save_action(self):
        request = action_request.ActionRequest(
            ActionType=ActionTypes.Save,             
            ManagerKey=StringValue(value=self.manager_key),
            AuthenticationToken=StringValue(value=self.auth_token)
            
        )
        metadata = [
                    ("subscription-id", str(self.subscription_id)),
                    ("user-id", "1") ,
                    ("authentication-token", str(self.auth_token)),
                    ("manager-key", str(self.manager_key)),
                    ("x-capability", "primary")
                    ]    
        try:
            response = self.action_stub.PerformAction(request, metadata=metadata)
            print("SetProperty Response:", MessageToJson(response))
            return response
        except grpc.RpcError as e:
            print(f"SetProperty failed: {e.code()} - {e.details()}")
            return None


if __name__ == "__main__":
    # Create client object
    client = ExcellonClient(
        server_url="grpc-loadtst.excelloncloud.com:443",
        cert_path=r"D:\LocustgRPC\locustfile\cert\excelloncloud.crt"
    )

    # Perform login
    if client.login():
        # Call second API only if login successful
        client.get_entity()
        client.companyid_action()
        client.branchid_action()
        client.enquiry_channel_action()
        client.lead_type_action()
        client.recorded_by_action()
        client.recorded_date_action()
        client.salesperson_action()
        client.firstname_action()
        client.lastname_action()
        client.gender_action()
        client.mobile_number_action()
        client.addressline1_action()
        client.zip_action()
        client.model_selection_action()
        client.save_action()
