from locust import SequentialTaskSet, task
from locust.user.task import StopUser
from client.Excellon_client import ExcellonClient
from protos.enums import entity_type_names_pb2 as Types_names

class Quote_UsingParent_flow(SequentialTaskSet):
    def  on_start(self):
        self.Excellonclient = ExcellonClient(
            "grpc-loadtst.excelloncloud.com:443",
            "cert/excelloncloud.crt"
        )
    @task
    def step_1_login(self):
        if not self.Excellonclient.login():
            pass
        
    @task
    def step_2_get_entity(self):
        self.Excellonclient.get_entity(entity_type=Types_names.QuoteDocument, view_id=2005)
           
        
    @task
    def step_3_set_property(self):
        self.Excellonclient.set_property("CompanyID", 2, "System.Int32")

    @task
    def step_4_load_datasource(self):
        self.Excellonclient.Data_source_action(2,30577)
        
    @task
    def step_5_Selection_parent(self):
        self.Excellonclient.set_property("CreateFrom","VMLDD/05092025/15", "System.String")  

    @task
    def Step_6_Save_action(self):
        self.Excellonclient.save_action()      
        raise StopUser
  

 