from locust import SequentialTaskSet, task
from locust.user.task import StopUser
from client.Excellon_client import ExcellonClient
from protos.enums import entity_type_names_pb2 as Types_names

class Quote_flow(SequentialTaskSet):
    def  on_start(self):
        self.Excellonclient = ExcellonClient(
            "grpc-loadtst.excelloncloud.com:443",
            "cert/excelloncloud.crt"
        )
    @task
    def step_1_login(self):
        if not self.Excellonclient.login():
            raise StopUser()
        
    @task
    def step_2_get_entity(self):
        self.Excellonclient.get_entity(entity_type=Types_names.QuoteDocument, view_id=2005)
           
        
    @task
    def step_3_set_property(self):
        self.Excellonclient.set_property("CompanyID", 2, "System.Int32")

    @task
    def step_4_set_property(self):
        self.Excellonclient.set_property("BranchID", 10, "System.Int32")    

    @task
    def step_5_set_property(self):
        self.Excellonclient.set_property("ContactCode", "BAL", "System.String")


    @task
    def step_7_set_property(self):
        self.Excellonclient.set_property("SalePersonID", 4, "System.Int64")   

    @task
    def step_8_set_property(self):
        self.Excellonclient.set_property("DeliveryDate", "2025-09-05T00:00:00Z", "System.DateTime")
    
    @task
    def step_9_set_property(self):
        self.Excellonclient.set_property("SourceID", 2, "System.Int64")

    @task
    def step_12_set_property(self):
        self.Excellonclient.set_property(
            "ItemCode", "00DH31", "System.String",
            entity_type=Types_names.QuoteLine,
            guid="00000000-0000-0000-0000-000000000000",
            relation="QuoteLines",
            parent_guid=self.Excellonclient.Guid_key
        )
            
    @task
    def Save(self):
        self.Excellonclient.save_action()
        raise StopUser()   