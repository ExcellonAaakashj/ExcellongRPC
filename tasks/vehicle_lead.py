from locust import SequentialTaskSet, task, User
from locust.user.task import StopUser
from client.Excellon_client import ExcellonClient
from protos.enums import entity_type_names_pb2 as Types_names
from utils.user_loader import CSVLoader

vehicle_csv_load = CSVLoader("vehicle_lead.csv", round_robin=True)


class VehicleLead_Flow(SequentialTaskSet):
    def on_start(self):
        self.user_data=vehicle_csv_load.get_user()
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
            print("Login Failed")

    @task
    def step_2_get_entity(self):
        self.Excellonclient.get_entity(entity_type=Types_names.LeadDocument, view_id=1928)

    @task
    def step_3_companyid(self):
        self.Excellonclient.set_property(
            property_name="CompanyID",
            value=self.user_data["CompanyID"],
             value_type= "System.Int64")

    @task
    def step_4_branchid(self):
        self.Excellonclient.set_property(
            property_name="BranchID", 
            value=self.user_data["BranchID"], 
            value_type="System.Int64")

    @task
    def step_5_enquiry_channel(self):
        self.Excellonclient.set_property(
            property_name="EnquiryChannel", 
            value=self.user_data["EnquiryChannel"], 
            value_type="System.Int16")

    @task
    def step_6_lead_type(self):
        self.Excellonclient.set_property(
            property_name="LeadType", 
            value=self.user_data["LeadType"], 
            value_type="System.Int16")

    @task
    def step_7_recorded_contact(self):
        self.Excellonclient.set_property(
            property_name="RecordedContactID", 
            value=self.user_data["RecordedContactID"],
             value_type= "System.Int64")

    @task
    def step_8_recorded_date(self):
        self.Excellonclient.set_property(
            property_name="RecordedDate", 
            value=self.user_data["RecordedDate"],
             value_type= "System.DateTime")

    @task
    def step_9_owner_contact(self):
        self.Excellonclient.set_property(
            property_name="OwnerContactID", 
            value=self.user_data["OwnerContactID"], 
            value_type="System.Int64")

    @task
    def step_10_firstname(self):
        self.Excellonclient.set_property(
            property_name="FirstName",
             value=self.user_data["FirstName"], 
             value_type="System.String")

    @task
    def step_11_lastname(self):
        self.Excellonclient.set_property(
            property_name="LastName", 
            value=self.user_data["LastName"], 
            value_type="System.String")

    @task
    def step_12_gender(self):
        self.Excellonclient.set_property(
            property_name="Gender", 
            value=self.user_data["Gender"], 
            value_type="System.Int16")

    @task
    def step_13_mobile(self):
        self.Excellonclient.set_property(
            property_name="Mobile", 
            value=self.user_data["Mobile"],
            value_type="System.String")

    @task
    def step_14_addressline1(self):
        self.Excellonclient.set_property(
            property_name="AddressLine1", 
            value=self.user_data["AddressLine1"], 
            value_type="System.String")

    @task
    def step_15_zip(self):
        self.Excellonclient.set_property(
            property_name="Zip", 
            value=self.user_data["Zip"], 
            value_type="System.String")

    @task
    def step_16_model_selection(self):
        self.Excellonclient.set_property(
            property_name="ItemCode", 
            value=self.user_data["ItemCode"], 
            value_type="System.String",
            entity_type=Types_names.LeadLine,
            guid="00000000-0000-0000-0000-000000000000",
            relation="LeadLines",
            parent_guid=self.Excellonclient.Guid_key
        )

    @task
    def step_17_save(self):
        self.Excellonclient.save_action()
        raise StopUser()
        

