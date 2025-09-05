from locust import SequentialTaskSet, task
from locust.user.task import StopUser
from client.Excellon_client import ExcellonClient
from protos.enums import entity_type_names_pb2 as Types_names

class Vehicle_sale_order_flow(SequentialTaskSet):
    def  on_start(self):
        self.Excellonclient = ExcellonClient(
            "grpc-loadtst.excelloncloud.com:443",
            "cert/excelloncloud.crt"
        )
    @task
    def step_1_login(self):
        if not self.Excellonclient.login():
            raise StopUser
        
    @task
    def step_2_get_entity(self):
        self.Excellonclient.get_entity(entity_type=Types_names.SaleOrderDocument, view_id=1730)
           
        
    @task
    def step_3_set_property(self):
        self.Excellonclient.set_property("CompanyID", 2, "System.Int32")

    @task
    def step_4_set_property(self):
        self.Excellonclient.set_property("BranchID", 12, "System.Int32")    

    @task
    def step_5_set_property(self):
        self.Excellonclient.set_property("SalesPersonCode", "MEC-001", "System.String")


    @task
    def step_6_set_property(self):
        self.Excellonclient.set_property("ContactCode", "ES", "System.String")   

    @task
    def step_7_set_property(self):
        self.Excellonclient.set_property(
            "ItemCode", "00DH31", "System.String",
            entity_type=Types_names.SaleOrderLine,
            guid="00000000-0000-0000-0000-000000000000",
            relation="SaleOrderLines",
            parent_guid=self.Excellonclient.Guid_key
        )

    @task
    def Step_8_set_property(self):
        self.Excellonclient.set_property(
            "Qty", 1, "System.Double",
            entity_type=Types_names.SaleOrderLine,
            guid=self.Excellonclient.newGuid_key,
            relation="SaleOrderLines",
            parent_guid=self.Excellonclient.Guid_key
        )
        
    @task
    def Save(self):
        self.Excellonclient.save_action()
        raise StopUser()
         