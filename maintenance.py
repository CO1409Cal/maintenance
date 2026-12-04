from enum import Enum
from pydantic import BaseModel
from pydantic.dataclasses import dataclass
import datetime
import helperfunctions as h

h = h.HelperFunctions
# Set alias for helper functions


class Priority(str, Enum):
    high = "high"
    medium = "medium"
    low = "low"

machine_names = h.get_machine_names()  # Get machine names from helper functions


class Maintenance(BaseModel):
    maintenance_id: int = 0 
    machine: str = ""
    description: str = ""
    type: str = ""
    date: str
    downtime: float = 0
    priority: Priority = Priority.low
    cost: float  = 0.0


    def create_task(Maintenance):

        maintenance_task = Maintenance(
            maintenance_id = h.find_next_id("maintenance.json"), #Automatically increment off last ID
            machine = h.reinput("str", "Enter machine name such as 'machine-01' : ", check=h.one_of(*machine_names)), 
            description = h.reinput("str", "Enter description of maintenance : "),
            date =  h.reinput("date", "Enter date YYYY-MM-DD: "),
            downtime = h.reinput("float", "Enter downtime in hours: "),
            priority = Priority(h.reinput("str", "Enter priority (high, medium, low): ", check=Priority)),
            cost = h.reinput("float", "Enter the cost of the Maintenance: ")
        )
        maintenance_data = h.auto_type(maintenance_task)
        h.write_to_file(maintenance_data, "maintenance.json")
        return maintenance_data




    def automatic_maintenance(Maintenance):
        machine_data = h.read_file("machines.json")
        day_in_seconds = (24*60) *60 #24 hours in seconds
        todays_date = datetime.datetime.now() #Get os date and time  


        for i in machine_data:
            if i["uptime"] >= day_in_seconds or i["maintenanceAlerts"] != "":
                maintenance_task = Maintenance(
                    description = f"Automatic, {i["maintenanceAlerts"] or "uptime over 24 hours"}",
                    date = str(todays_date.date()),
                    downtime = h.auto_downtime(i) , 
                    priority = Priority.medium,
                    machine = i["name"]
                )
                cost = h.auto_cost(i, maintenance_task.downtime)
                maintenance_task.cost = cost
                maintenance_task = h.auto_type(maintenance_task)
                if not h.check_for_duplicates(maintenance_task):
                    maintenance_task["maintenance_id"] = h.find_next_id("maintenance.json")
                    h.write_to_file(maintenance_task, "maintenance.json")

    
    def modify_task():
        print(f"Last 10 maintenance ids: {h.get_last_n_ids('maintenance.json', 10)}")
        task_id = h.reinput("int", "Enter the maintenance ID of the task you want to modify: ") 
        maintenance_data = h.read_file("maintenance.json")


        for task in maintenance_data:
            if task["maintenance_id"] == task_id:

                description = h.reinput("str", "Enter new description (leave blank to keep current): ", default=task["description"]) 
                date =  h.reinput("date", "Enter date YYYY-MM-DD: ", default=task["date"])
                downtime = h.reinput("float", "Enter new downtime in hours (leave blank to keep current): ", default=task["downtime"]) 
                priority = h.reinput("str", "Enter new priority (high, medium, low) (leave blank to keep current): ", check=Priority, default=task["priority"]) 
                cost = h.reinput("float", "Enter new cost (leave blank to keep current): ", default=task["cost"])

                task["description"] = description
                task["date"] = date
                task["downtime"] = downtime
                task["priority"] = priority        
                task["cost"] = cost

                h.overwrite_file(maintenance_data,"maintenance.json")  
                print(f"Task with ID {task_id} has been modified.")
                pass

    def delete_task():
        print(f"Last 10 maintenance ids: {h.get_last_n_ids('maintenance.json', 10)}")
        task_id = h.reinput("int", "Enter the maintenance ID of the task you want to delete: ")
        maintenance_data = h.read_file("maintenance.json")

        for i in maintenance_data:
            if i["maintenance_id"] == task_id:

                maintenance_data.remove(i)
                h.overwrite_file(maintenance_data,"maintenance.json")  
                #Rewrites the entire file, which may get slow if the file starts to get big, so move to a database if it does.
                print(f"Task with ID {task_id} has been deleted.")
                h.reset_id_count()
                return
            
        print(f"No task found with ID {task_id}.")
        

    def display_task():
        print(f"Last 10 maintenance ids: {h.get_last_n_ids('maintenance.json', 10)}")
        task_id = h.reinput("str", "Enter the maintenance ID of the task you want to display or the machine name:  ") 
        maintenance_data = h.read_file("maintenance.json")
        try: task_id = int(task_id)
        except ValueError, TypeError: pass

        for i in maintenance_data:
            if i["maintenance_id"] == task_id or i["machine"] == task_id:
                w = max(len(i['description']), len("Description")) 
                print(f"{'ID':<4}| {'Description':<{w}} | {'Date':<10} | {'Downtime':<8} | {'Priority':<8} | {'Cost':<10}")
                print(f"{'-' * 4}| {'-' * w} | {'-' * 10} | {'-' * 8} | {'-' * 8} | {'-' * 10}")
                print(f"{i['maintenance_id']:<4}| {i['description']:<{w}} | {i['date']:<10} | {i['downtime']:<8} | {i['priority']:<8} | {i['cost']:<10.2f} \n")

        input("Press Enter to return to the menu.... ")




#--------------------#
