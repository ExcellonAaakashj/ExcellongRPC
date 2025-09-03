from locust import SequentialTaskSet, task
from client.Excellon_client import ExcellonClient
from helper.events import record_locust_request
from locust.user.task import StopUser


class LeadDocumentFlow(SequentialTaskSet):

    def on_start(self):
        # Setup client at the start
        self.excellon = ExcellonClient(
            server_url="grpc-loadtst.excelloncloud.com:443",
            cert_path="cert/excelloncloud.crt"
        )
        
        # Perform login before starting tasks
        success = record_locust_request(
            name="Login",
            request_type="grpc",
            func=self.excellon.login
        )
        if not success:
            raise StopUser("Login failed – cannot start test flow")
        record_locust_request(
            name="GetEntity",
            request_type="grpc",
            func=self.excellon.get_entity)

    @task
    def step_1_company(self):
     record_locust_request(
            name="CompanyIDAction",
            request_type="grpc",
            func= self.excellon.companyid_action)

    @task
    def step_2_branch(self):
        record_locust_request(
            name="BranchIDAction",
            request_type="grpc",
            func=self.excellon.branchid_action)

    @task
    def step_3_enquiry_channel(self):
        record_locust_request(
            name="EnquiryChannelAction",
            request_type="grpc",
            func=self.excellon.enquiry_channel_action)

    @task
    def step_4_lead_type(self):
        record_locust_request(
            name="LeadTypeAction",
            request_type="grpc",
            func= self.excellon.lead_type_action)

    @task
    def step_5_recorded_by(self):
        record_locust_request(
            name="RecordedByAction",
            request_type="grpc",
            func= self.excellon.recorded_by_action)

    @task
    def step_6_recorded_date(self):
        record_locust_request(
            name="RecordedDateAction",
            request_type="grpc",
            func=self.excellon.recorded_date_action)

    @task
    def step_7_salesperson(self):
        record_locust_request(
            name="SalespersonAction",
            request_type="grpc",
            func=self.excellon.salesperson_action)

    @task
    def step_8_firstname(self):
        record_locust_request(
            name="FirstNameAction",
            request_type="grpc",
            func=self.excellon.firstname_action)

    @task
    def step_9_lastname(self):
        record_locust_request(
            name="LastNameAction",
            request_type="grpc",
            func=self.excellon.lastname_action)

    @task
    def step_10_gender(self):
        record_locust_request(
            name="GenderAction",
            request_type="grpc",
            func= self.excellon.gender_action)

    @task
    def step_11_mobile(self):
        record_locust_request(
            name="MobileNumberAction",
            request_type="grpc",
            func=self.excellon.mobile_number_action)

    @task
    def step_12_addressline1(self):
        record_locust_request(
            name="AddressLine1Action",
            request_type="grpc",
            func=self.excellon.addressline1_action)

    @task
    def step_13_zip(self):
        record_locust_request(
            name="ZipAction",
            request_type="grpc",
            func=self.excellon.zip_action)

    @task
    def step_14_model_selection(self):
        record_locust_request(
            name="ModelSelectionAction",
            request_type="grpc",
            func= self.excellon.model_selection_action)

    @task
    def step_15_save(self):
        record_locust_request(
            name="SaveAction",
            request_type="grpc",
            func=self.excellon.save_action)

        raise StopUser()  # End the user after completing the flow 
