# client/excellon_client.py
import time
import grpc
from locust import events

# protos
from protos.auth import auth_service_pb2_grpc, login_request_pb2
from protos.navigation import navigation_service_pb2_grpc, navigation_request_pb2
from protos.action import action_request_pb2 as action_request
from protos.action import action_set_property_pb2 as set_property
from protos.action import action_service_pb2_grpc
from protos.base import custom_object_pb2 as base
from protos.enums import entity_type_names_pb2 as Types_names
from protos.enums import server_action_type_pb2 as ActionTypes

# wrappers / timestamp / json helper
from google.protobuf.wrappers_pb2 import StringValue, Int32Value, Int64Value
from google.protobuf.timestamp_pb2 import Timestamp
from google.protobuf.json_format import MessageToJson


def _record_locust_request(name: str, request_type: str, func, *args, **kwargs):
    """
    Simple wrapper to record a request in Locust UI.
    - name: the label shown in Locust (e.g. "Login", "SetProperty(CompanyID)")
    - request_type: e.g. "grpc"
    - func: callable that performs the grpc call and returns the proto response
    """
    start = time.time()
    try:
        resp = func(*args, **kwargs)
        elapsed_ms = int((time.time() - start) * 1000)
        events.request.fire(
            request_type=request_type,
            name=name,
            response_time=elapsed_ms,
            response_length=0,
            exception=None,
        )
        return resp
    except Exception as e:
        elapsed_ms = int((time.time() - start) * 1000)
        events.request.fire(
            request_type=request_type,
            name=name,
            response_time=elapsed_ms,
            response_length=0,
            exception=e,
        )
        raise


class ExcellonClient:
    def __init__(self, server_url: str, cert_path: str):
        # load cert & create secure channel
        with open(cert_path, "rb") as f:
            trusted_certs = f.read()
        credentials = grpc.ssl_channel_credentials(root_certificates=trusted_certs)
        self.channel = grpc.secure_channel(server_url, credentials)

        # stubs
        self.auth_stub = auth_service_pb2_grpc.AuthServiceStub(self.channel)
        self.entity_stub = navigation_service_pb2_grpc.NavigationServiceStub(self.channel)
        self.action_stub = action_service_pb2_grpc.ActionServiceStub(self.channel)

        # runtime correlation fields
        self.auth_token = None
        self.profile_key = None
        self.subscription_id = None
        self.manager_key = None
        self.Guid_key = None

    # ---------- helpers ----------
    def _unwrap(self, wrapper):
        try:
            return getattr(wrapper, "value", None) if wrapper is not None else None
        except Exception:
            return None

    def _metadata(self):
        return [
            ("subscription-id", str(self.subscription_id)),
            ("user-id", "1"),
            ("authentication-token", str(self.auth_token)),
            ("manager-key", str(self.manager_key)),
            ("x-capability", "primary"),
        ]

    # ---------- login ----------
    def login(self, username: str = "dms", password: str = "123") -> bool:
        def _do_login():
            req = login_request_pb2.LoginRequest(
                UserName=StringValue(value=username),
                Password=StringValue(value=password),
                ClientType=Int32Value(value=1),
            )
            resp = self.auth_stub.LogIn(req)
            if getattr(resp, "IsLogInSuccessful", False):
                self.auth_token = self._unwrap(getattr(resp, "AuthenticationToken", None))
                self.profile_key = self._unwrap(getattr(resp, "ProfileManagerKey", None))
                self.subscription_id = self._unwrap(getattr(resp, "SubscriptionID", None))
                return True
            return False

        return _record_locust_request("Login", "grpc", _do_login)

    # ---------- get_entity ----------
    def get_entity(self, entity_type=Types_names.LeadDocument, view_id: int = 1928):
        def _do_get_entity():
            if not self.auth_token:
                raise Exception("Must login first")

            req = navigation_request_pb2.EntityRequest(
                EntityType=entity_type,
                EntityID=0,
                CompanyID=2,
                EntityViewID=view_id,
                IsArchive=False,
                ArchiveDbStoreType=Int32Value(value=0),
                AuthenticationToken=StringValue(value=self.auth_token),
                ManagerKey=StringValue(value=self.profile_key),
                RequestKey=StringValue(value=self.subscription_id),
                ClientType=Int32Value(value=1),
                UserAgent=StringValue(value="0"),
            )

            resp = self.entity_stub.Navigate(req, metadata=self._metadata())

            # extract Guid_key robustly (EntityDataMap, EntityKey, nested Entity.EntityKey)
            self.Guid_key = None
            entity_data_map = getattr(resp, "EntityDataMap", None)
            if entity_data_map:
                for item in entity_data_map:
                    candidate = getattr(item, "EntityKey", None)
                    if candidate is None:
                        continue
                    extracted = None
                    try:
                        extracted = getattr(candidate, "value", None)
                    except Exception:
                        extracted = None
                    if not extracted and isinstance(candidate, str):
                        extracted = candidate
                    if extracted:
                        self.Guid_key = extracted
                        break

            # fallback locations
            if not self.Guid_key:
                self.Guid_key = self._unwrap(getattr(resp, "EntityKey", None))
            if not self.Guid_key and hasattr(resp, "Entity"):
                self.Guid_key = self._unwrap(getattr(resp.Entity, "EntityKey", None))

            # manager key
            self.manager_key = self._unwrap(getattr(resp, "ManagerKey", None))

            return resp

        return _record_locust_request("GetEntity", "grpc", _do_get_entity)

    # ---------- generic set_property (matches your working payload exactly) ----------
    def set_property(
        self,
        property_name: str,
        value,
        value_type: str,
        *,
        entity_type=Types_names.LeadDocument,
        guid: str = None,
        relation: str = None,
        parent_guid: str = None,
    ):
        """
        Build the exact payload you used:
        action_request.ActionRequest(
            ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
            SetPropertyData=set_property.ServerActionSetPropertyData(
                EntityType=...,
                Guid=StringValue(value=...),
                PropertyName=StringValue(value=...),
                PropertyValue=base.CustomObject(
                    Type=StringValue(value="System.Int64"),
                    ValueInt64=Int64Value(value=2)
                )
            )
        )
        """

        def _do_set_property():
            # build CustomObject with Type and the correct value field
            # Type must be a StringValue wrapper
            cust = base.CustomObject(Type=StringValue(value=value_type))

            # populate correct field on CustomObject
            vt = (value_type or "").lower()
            if vt == "system.int64":
                # use Int64Value wrapper
                cust.ValueInt64.CopyFrom(Int64Value(value=int(value)))
            elif vt in ("system.int32", "system.int16", "system.int"):
                cust.ValueInt32.CopyFrom(Int32Value(value=int(value)))
            elif vt == "system.datetime":
                ts = Timestamp()
                # accept either string ISO or Timestamp instance
                if isinstance(value, str):
                    # expects RFC3339/ISO string like "2025-09-03T00:00:00Z"
                    ts.FromJsonString(value)
                elif isinstance(value, Timestamp):
                    ts = value
                else:
                    # fallback to current time
                    ts.GetCurrentTime()
                cust.ValueDateTime.CopyFrom(ts)
            else:
                # default -> string
                cust.ValueString.CopyFrom(StringValue(value=str(value)))

            # build SetPropertyData
            set_data = set_property.ServerActionSetPropertyData(
                EntityType=entity_type,
                Guid=StringValue(value=(guid or self.Guid_key)) if (guid or self.Guid_key) else None,
                PropertyName=StringValue(value=property_name),
                PropertyValue=cust,
            )

            # optional parent/relation (for child records)
            if parent_guid:
                set_data.ParentGuid.CopyFrom(StringValue(value=parent_guid))
            if relation:
                set_data.RelationName.CopyFrom(StringValue(value=relation))

            # build the ActionRequest exactly like your working payload
            req = action_request.ActionRequest(
                ActionType=ActionTypes.ServerActionType.Value("SetProperty"),
                SetPropertyData=set_data,
            )

            # perform action
            resp = self.action_stub.PerformAction(req, metadata=self._metadata())
            # debug/log line (you can comment out)
            print(f"SetProperty({property_name}) response:", MessageToJson(resp))
            return resp

        return _record_locust_request(f"SetProperty({property_name})", "grpc", _do_set_property)

    # ---------- save ----------
    def save_action(self):
        def _do_save():
            req = action_request.ActionRequest(
                ActionType=ActionTypes.Save,
                ManagerKey=StringValue(value=self.manager_key),
                AuthenticationToken=StringValue(value=self.auth_token),
            )
            resp = self.action_stub.PerformAction(req, metadata=self._metadata())
            print("Save response:", MessageToJson(resp))
            return resp

        return _record_locust_request("Save", "grpc", _do_save)
