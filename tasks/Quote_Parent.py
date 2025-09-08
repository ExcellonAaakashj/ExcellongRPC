from locust import SequentialTaskSet, task
from locust.user.task import StopUser
from client.Excellon_client import ExcellonClient
from protos.enums import entity_type_names_pb2 as Types_names
from utils.user_loader import CSVLoader

quote_parent_CSV_load = CSVLoader("quote_parent.csv", round_robin=True)

class Quote_UsingParent_flow(SequentialTaskSet):
    def  on_start(self):
        self.user_data = quote_parent_CSV_load.get_user()
        self.Excellonclient = ExcellonClient(
            "grpc-loadtst.excelloncloud.com:443",
            "cert/excelloncloud.crt"
        )
    @task
    def step_1_login(self):
        if not self.Excellonclient.login(
            UserName=self.user_data["username"],
            Password=self.user_data["password"]
        ):
            print("Login failed")
        
    @task
    def step_2_get_entity(self):
        self.Excellonclient.get_entity(entity_type=Types_names.QuoteDocument, view_id=2005)
           
        
    @task
    def step_3_set_property(self):
        self.Excellonclient.set_property(
            property_name="CompanyID", 
            value=self.user_data["CompanyID"], 
            value_type="System.Int32"
            )

    @task
    def step_4_load_datasource(self):
        self.Excellonclient.Data_source_action(
            companyid=int(self.user_data["CompanyID"]),
            fieldid=30577)
        
    @task
    def step_5_Selection_parent(self):
        self.Excellonclient.set_property(
            property_name="CreateFrom",
            value=self.user_data["CreateFrom"], 
            value_type="System.String")  

    @task
    def Step_6_Save_action(self):
        self.Excellonclient.save_action()      
        raise StopUser
  

 