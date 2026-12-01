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



class Maintenance(BaseModel):
    maintenance_id: int = 0 
    description: str = ""
    type: str = ""
    date: str
    downtime: float = 0
    priority: Priority = Priority.low
    cost: float  = 0.0


    def create_task(Maintenance):

        maintenance_task = Maintenance(
            maintenance_id = h.find_next_id("maintenance.json"), #Automatically increment off last ID
            description = h.reinput("str", "Enter description of maintenance : "),
            date =  h.reinput("date", "Enter date YYYY-MM-DD: "),
            downtime = h.reinput("float", "Enter downtime in hours: "),
            priority = Priority(h.reinput("str", "Enter priority (high, medium, low): ", check=Priority)),
            cost = h.reinput("float", "Enter the cost of the Maintenance: ")
        )

        maintenance_data = maintenance_task.model_dump()
        downtime = maintenance_data["downtime"]
        if downtime > 1 and downtime < 3 :
            maintenance_data["type"] = "Routine"
        elif maintenance_data["priority"] == "high" :
            maintenance_data["type"] = "Urgent"
        else:
            maintenance_data["type"] = "Preventative"
        print("Maintenance Task create_taskd: ")

        return maintenance_data




    def automatic_maintenance(Maintenance):
        machine_data = h.read_file("machines.json")
        day_in_seconds = (24*60) *60 #24 hours in seconds
        todays_date = datetime.datetime.now() #Get os date and time  


        for i in machine_data:
            if i["uptime"] >= day_in_seconds or i["maintenanceAlerts"] != "":
                maintenance_task = Maintenance(
                    maintenance_id = h.find_next_id("maintenance.json"),
                    description = f"Automatic, {i["maintenanceAlerts"]}",
                    date = str(todays_date.date()),
                    downtime = h.auto_downtime(i) , #todo: Add rule based method to determine downtime
                    priority = Priority.medium,
                    cost = 10, #todo: add rule based method to determine cost
                )# add auto type determining
                if not h.check_for_duplicates(maintenance_task.model_dump()):
                    h.write_to_file(maintenance_task.model_dump(), "maintenance.json")


    def modify_task():
        task_id = h.reinput("int", "Enter the maintenance ID of the task you want to modify: ")
        maintenance_data = h.read_file("maintenance.json")


        for i in maintenance_data:
            if i["maintenance_id"] == task_id:

                [description] = h.reinput("str", "Enter new description (leave blank to keep current): ") 
                [date] =  h.reinput("date", "Enter date YYYY-MM-DD: ", default=i["date"])
                [downtime] = h.reinput("float", "Enter new downtime in hours (leave blank to keep current): ") 
                [priority] = h.reinput("str", "Enter new priority (high, medium, low) (leave blank to keep current): ", check="Priority") 
                [cost] = h.reinput("float", "Enter new cost (leave blank to keep current): ")

                i["description"] = description
                i["date"] = date
                i["downtime"] = downtime
                i["priority"] = priority        
                i["cost"] = cost

                h.write_to_file(maintenance_data, "maintenance.json", Isjson="yes")
                print(f"Task with ID {task_id} has been modified.")
                pass

    def delete_task():
        task_id = h.reinput("int", "Enter the maintenance ID of the task you want to delete: ")
        maintenance_data = h.read_file("maintenance.json")

        for i in maintenance_data:
            if i["maintenance_id"] == task_id:

                maintenance_data.remove(i)
                h.write_to_file(maintenance_data, "maintenance.json", Isjson="no") #calls helper function to write data to file
                print(f"Task with ID {task_id} has been deleted.")
                h.resetIdCount()
                return
            
        print(f"No task found with ID {task_id}.")
        

    def display_task():
        task_id = h.reinput("int", "Enter the maintenance ID of the task you want to display: ")
        maintenance_data = h.read_file("maintenance.json")

        for i in maintenance_data:
            if i["maintenance_id"] == task_id:
                print(i["maintenance_id"])
                print(i["description"])
                print(i["date"])
                print(i["downtime"])
                print(i["priority"])
                print(i["cost"])



#--------------------#



def main():
    Maintenance.automatic_maintenance(Maintenance)
    while True: #Todo: add menu to select between creating, modifying, deleting, or displaying maintenance tasks
        h.write_to_file(Maintenance.create_task(Maintenance), "maintenance.json")
        Maintenance.display_task()

if __name__ == "__main__":
    main()