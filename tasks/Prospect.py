from locust import SequentialTaskSet, task
from locust.user.task import StopUser
from client.Excellon_client import ExcellonClient
from protos.enums import entity_type_names_pb2 as Types_names
from utils.user_loader import CSVLoader

load_prospect_csv = CSVLoader("prospect.csv",round_robin=True)

class Prospect_flow(SequentialTaskSet):
    def  on_start(self):
        
        self.user_data=load_prospect_csv.get_user()

        self.Excellonclient = ExcellonClient(
            "grpc-loadtst.excelloncloud.com:443",
            "cert/excelloncloud.crt"
        )
    @task
    def step_1_login(self):
        if not self.Excellonclient.login(
            UserName=self.user_data["username"],
            Password=self.user_data["password"]):
            print("login failed")
        
    @task
    def step_2_get_entity(self):
        self.Excellonclient.get_entity(entity_type=Types_names.ProspectDocument, view_id=2380)
           
        
    @task
    def step_3_set_property(self):
        self.Excellonclient.set_property(
            property_name="CompanyID",  
            value=self.user_data["CompanyID"], 
            value_type="System.Int32")

    @task
    def step_4_set_property(self):
        self.Excellonclient.set_property(
            property_name="BranchID", 
            value=self.user_data["BranchID"], 
            value_type="System.Int32")    

    @task
    def step_5_set_property(self):
        self.Excellonclient.set_property(
            property_name="LeadType", 
            value=self.user_data["LeadType"], 
            value_type="System.Int16")


    @task
    def step_7_set_property(self):
        self.Excellonclient.set_property(
            property_name="RecordedContactCode", 
            value=self.user_data["RecordedContactCode"], 
            value_type="System.String")   

    @task
    def step_8_set_property(self):
        self.Excellonclient.set_property(
            property_name="RecordedDate", 
            value=self.user_data["RecordedDate"], 
            value_type="System.DateTime")
    
    @task
    def step_9_set_property(self):
        self.Excellonclient.set_property(
            property_name="SourceID", 
            value=self.user_data["SourceID"],
             value_type= "System.Int64")

    @task
    def step_10_set_property(self):
        self.Excellonclient.set_property(
            property_name="OwnerContactCode",
             value=self.user_data["OwnerContactCode"], 
             value_type="System.String")
    
    @task
    def step_11_set_property(self):
        self.Excellonclient.set_property(
            property_name="ContactCode", 
            value=self.user_data["ContactCode"], 
            value_type="System.String")

    @task
    def step_12_set_property(self):
        self.Excellonclient.set_property(
            property_name="ItemCode", 
            value=self.user_data["ItemCode"], 
            value_type="System.String",
            entity_type=Types_names.ProspectLine,
            guid="00000000-0000-0000-0000-000000000000",
            relation="ProspectLines",
            parent_guid=self.Excellonclient.Guid_key
        )

    @task
    def step_13_set_property(self):
        self.Excellonclient.set_property(
            property_name="Rate", 
            value=self.user_data["Rate"], 
            value_type="System.Double",
            entity_type=Types_names.ProspectLine,
            guid=self.Excellonclient.newGuid_key,
            relation="ProspectLines",
            parent_guid=self.Excellonclient.Guid_key
        )

    @task
    def step_14_set_property(self):
        self.Excellonclient.save_action()
        return
        