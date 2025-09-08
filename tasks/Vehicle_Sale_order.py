from locust import SequentialTaskSet, task
from locust.user.task import StopUser
from client.Excellon_client import ExcellonClient
from protos.enums import entity_type_names_pb2 as Types_names
from utils.user_loader import CSVLoader

vehicle_sale_order_CSV_load = CSVLoader("vehicle_sale_order.csv", round_robin=True)


class Vehicle_sale_order_flow(SequentialTaskSet):
    def  on_start(self):
        self.user_data = vehicle_sale_order_CSV_load.get_user()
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
            print("Login fail")
        
    @task
    def step_2_get_entity(self):
        self.Excellonclient.get_entity(entity_type=Types_names.SaleOrderDocument, view_id=1730)
           
        
    @task
    def step_3_set_property(self):
        self.Excellonclient.set_property(
            property_name="CompanyID", 
            value=self.user_data["CompanyID"], 
            value_type="System.Int32"
            )

    @task
    def step_4_set_property(self):
        self.Excellonclient.set_property(
            property_name="BranchID", 
            value=self.user_data["BranchID"], 
            value_type="System.Int32")    

    @task
    def step_5_set_property(self):
        self.Excellonclient.set_property(
            property_name="SalesPersonCode", 
            value=self.user_data["SalesPersonCode"], 
            value_type="System.String")


    @task
    def step_6_set_property(self):
        self.Excellonclient.set_property(
            property_name="ContactCode", 
            value=self.user_data["ContactCode"], 
            value_type="System.String")   

    @task
    def step_7_set_property(self):
        self.Excellonclient.set_property(
            property_name="ItemCode", 
            value=self.user_data["ItemCode"], 
            value_type="System.String",
            entity_type=Types_names.SaleOrderLine,
            guid="00000000-0000-0000-0000-000000000000",
            relation="SaleOrderLines",
            parent_guid=self.Excellonclient.Guid_key
        )

    @task
    def Step_8_set_property(self):
        self.Excellonclient.set_property(
            property_name="Qty", 
            value=self.user_data["Qty"], 
            value_type="System.Double",
            entity_type=Types_names.SaleOrderLine,
            guid=self.Excellonclient.newGuid_key,
            relation="SaleOrderLines",
            parent_guid=self.Excellonclient.Guid_key
        )
        
    @task
    def Save(self):
        self.Excellonclient.save_action()
        raise StopUser()
         