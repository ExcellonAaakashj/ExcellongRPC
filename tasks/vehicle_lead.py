from locust import SequentialTaskSet, task, User
from locust.user.task import StopUser
from client.Excellon_client import ExcellonClient
from protos.enums import entity_type_names_pb2 as Types_names


class VehicleLead_Flow(SequentialTaskSet):
    def on_start(self):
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
        self.Excellonclient.get_entity(entity_type=Types_names.LeadDocument, view_id=1928)

    @task
    def step_3_companyid(self):
        self.Excellonclient.set_property("CompanyID",2, "System.Int64")

    @task
    def step_4_branchid(self):
        self.Excellonclient.set_property("BranchID", 10, "System.Int64")

    @task
    def step_5_enquiry_channel(self):
        self.Excellonclient.set_property("EnquiryChannel", 2, "System.Int64")

    @task
    def step_6_lead_type(self):
        self.Excellonclient.set_property("LeadType", 2, "System.Int16")

    @task
    def step_7_recorded_contact(self):
        self.Excellonclient.set_property("RecordedContactID", 1, "System.Int64")

    @task
    def step_8_recorded_date(self):
        self.Excellonclient.set_property("RecordedDate", "2025-09-04T00:00:00Z", "System.DateTime")

    @task
    def step_9_owner_contact(self):
        self.Excellonclient.set_property("OwnerContactID", 4, "System.Int64")

    @task
    def step_10_firstname(self):
        self.Excellonclient.set_property("FirstName", "Aakash", "System.String")

    @task
    def step_11_lastname(self):
        self.Excellonclient.set_property("LastName", "Test", "System.String")

    @task
    def step_12_gender(self):
        self.Excellonclient.set_property("Gender", 1, "System.Int64")

    @task
    def step_13_mobile(self):
        self.Excellonclient.set_property("Mobile", "7391008976", "System.String")

    @task
    def step_14_addressline1(self):
        self.Excellonclient.set_property("AddressLine1", "Excellon Tower", "System.String")

    @task
    def step_15_zip(self):
        self.Excellonclient.set_property("Zip", "440022", "System.String")

    @task
    def step_16_model_selection(self):
        self.Excellonclient.set_property(
            "ItemCode", "00DH49", "System.String",
            entity_type=Types_names.LeadLine,
            guid="00000000-0000-0000-0000-000000000000",
            relation="LeadLines",
            parent_guid=self.Excellonclient.Guid_key
        )

    @task
    def step_17_save(self):
        self.Excellonclient.save_action()
        raise StopUser()

