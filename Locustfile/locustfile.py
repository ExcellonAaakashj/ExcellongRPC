from locust import User, between, task, SequentialTaskSet
from tasks.Vehicle_lead import VehicleLead_Flow
from tasks.Prospect import Prospect_flow
from tasks.Quote import Quote_flow
from tasks.Quote_Parent import Quote_UsingParent_flow
from tasks.Vehicle_Sale_order import Vehicle_sale_order_flow
from gevent import spawn

class AllFlows(SequentialTaskSet):
     
   '''  @task
     def runflows(self):
         VehicleLead_Flow(self).run()
         Prospect_flow(self).run()
         Quote_flow(self).run()

         if self.enviroment.runner:
              self.user.environment.runner.quit()'''

class ExcellonUser(User):
     wait_time = between(1, 2)
     tasks = [Vehicle_sale_order_flow]

    
          

