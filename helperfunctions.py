import datetime
import json
import os



class HelperFunctions:
    #Helper functions
    #------------------------------------------------------------#
    #Files
    global next_id
    next_id = 0 

    @staticmethod #Static methods don't inherit any data from the class, meaning they can be used by other functions in the same class without needing self.
    def initialise_json(filename): #Creates an empty JSON file if one doesn't exist
        if not os.path.exists(filename) or os.path.getsize(filename) == 0:
            with open(filename, "w") as f:
                json.dump([], f, indent=4)

    @staticmethod    
    def write_to_file(data,filename,is_json="yes"): #Handles writing data to files
        if is_json == "yes": #If the filewrite is to json
            HelperFunctions.to_json(data,filename) 
            #This function creates valid syntax for JSON from pydantic objects

        if is_json == "no":
            with open(filename,"a+") as file:

                jsondata = json.dumps(data, indent=4)
                file.write(jsondata)

    @staticmethod
    def to_dict(data): 
            return json.loads(data)

    @staticmethod
    def read_file(filename): # Open and reads a file then returns a dict of the data
        try:
            with open(filename,"r") as file: 
                # Python automatically closes the file after its out of scope
                data = file.read()
                data = HelperFunctions.to_dict(data)
            return data 
        except FileNotFoundError as fe:
            if filename == "maintenance.json":
                with open(filename,"w") as file:
                    file.write("[")
            

           
    #JSON FILES
    #------------------------------------------------------------#
    @staticmethod
    def to_json(data,filename): #Provides better and valid formatting when writing to JSON files
        HelperFunctions.initialise_json(filename)
        
        with open(filename, "r+") as file:
            lines = file.read().strip()
            #Reads a file then strips whitespace (empty spaces or tabs)
            
            if lines.endswith("]"): #If the file ends with the closing JSON bracket
                file.seek(0, os.SEEK_END) 
                #Moves file cursor to the end of the file
                file.seek(file.tell() - 1)
                #Moves the file cursor to the current position decremented by 1
                file.truncate()   
                #Deletes character on file cursor
    
                if lines != "[]": #If the file isnt the JSON template but a full json file
                    file.seek(0, os.SEEK_END) 
                    file.seek(file.tell() - 2)
                    file.write(",\n") 
                    # Instead of deleting write over with a comma then a new line
            file.write(json.dumps(data, indent=4)) #Write data
            file.write("\n]") 
            #Completes JSON syntax with a closing bracket


    #------------------------------------------------------------#
    #Auto tasks
    global downtimeRules
    global costRules

    downtimeRules = { #Keyword found in the alert : hours of downtime. Dictionary order matters as the first match wins
    "power supply": 4,
    "oil": 2,
    "vibration": 2,
    "scheduled": 2,
    "coolant": 1
    }

    costRules = { #Keyword found in the alert : estimated parts cost in pounds
    "power supply": 150,
    "oil": 40,
    "vibration": 60,
    "scheduled": 20,
    "coolant": 15
    }


    @staticmethod
    def auto_downtime(machine):
        alert = machine["maintenanceAlerts"].lower()
        downtime = 1


        for key, hours in downtimeRules.items():
            if key in alert:
                downtime = hours
                break

        if not machine["online"]:
            downtime += 1 # An offline machine needs extra time to be brought online

        return HelperFunctions.validate_input("float", downtime)
    
    @staticmethod
    def auto_cost(machine, downtime):
        alert = machine["maintenanceAlerts"].lower()
        cost = 10
        labour_cost = downtime * 45

        for key, part_price in costRules.items():
            if key in alert:
                parts = part_price
                
                
        cost = parts + labour_cost
        cost = round(cost,2)
        return HelperFunctions.validate_input("float", cost)

    @staticmethod
    def auto_type(machine):

        machinetask = machine.model_dump()
        downtime = machinetask["downtime"]
        if downtime > 1 and downtime < 3 :
            machinetask["type"] = "Routine"
        elif machinetask["priority"] == "high" :
            machinetask["type"] = "Urgent"
        else:
            machinetask["type"] = "Preventative"

        return machinetask
            
        #------------------------------------------------------------#            
        #Misc
         #------------------------------------------------------------#


    @staticmethod
    def find_next_id(filename):
        machines = HelperFunctions.read_file(filename) 
        global next_id #calls variable into scope

        if filename == "machines.json": # Different files need different parsing
            for machine in machines: 
                #For every machine JSON object in machines

                for log in machine["maintenanceLog"].values(): 
                    # For every log in a machine, get their values.

                    if log["id"] > next_id: # If the log Id is bigger
                        next_id = log["id"] #Set next id to the same
                        
        elif filename == "maintenance.json" and next_id == 0:
            try:
                for task in machines:
                    if task["maintenance_id"] > next_id:
                        next_id = task["maintenance_id"]
            except TypeError:
                next_id += 1
                return next_id 
        elif next_id == 0:
            print("Invalid filename provided. Please use 'machines.json' or 'maintenance.json'.")
            return None
        else:
            next_id += 1
            return next_id
        next_id += 1 #todo: Implement binary search
        return next_id

    @staticmethod
    def reset_id_count(): #If a file is deleted the count for the next id needs to restart
        global next_id
        next_id = 0


    def reinput(data_type,data_input, default=None, check=None):  #Re-prompts until input is valid
        while True:
            raw = input(data_input).strip() 
            if not raw: #Blank keeps the default if one was given 
                if default is not None: return default
                print("Input cannot be blank"); continue
            value = HelperFunctions.validate_input(data_type, raw) #Prints its own error and returns None if invalid
            if value is None:
                continue
            try:
                return check(value) if check else value
            except ValueError as e: 
                print(f"Invalid input: {e}")


    @staticmethod
    def validate_input(data_type, data_input): #General validation function to keep main clean of excessive validation repitition
        match data_type:
            case "int":
                try: return int(data_input)
                except ValueError:
                    print("Invalid input. Please enter a valid integer.")
                    return None
            case "float":
                try: return float(data_input)
                except ValueError:
                    print("Invalid input. Please enter a valid float.")
                    return None
            case "str":
                try: return str(data_input)
                except ValueError:
                    print("Invalid input. Please enter a valid string.") 
                return None
            case "dict":
                try: return dict(data_input)
                except ValueError:
                    print("Invalid input. Please enter a valid dictionary.")
                    return None
            case "date":
                try: return str(datetime.datetime.strptime(data_input, "%Y-%m-%d").date())
                except ValueError:
                    print("Invalid date. Please use YYYY-MM-DD.")
                    return None
            case _:
                print("Invalid type specified. Please use 'int', 'float', 'str', 'date' or 'dict'.")
                return None



    @staticmethod
    def check_for_duplicates(newObject):
        if hasattr(newObject, "model_dump"): #Checks If object is pydantic model
            comparisonObject = newObject.model_dump()
             #Converts to dict
        else:
            comparisonObject = newObject 
            #else it stays the same as it was already a dict

        comparisonObject.pop("mainentance_id", None)
         #We don't want to compare the mainentance_id as it is unique and will always be different for each task.
        #If a task is the same but created on a different day, it won't be considered a duplicate. This stops the same task being created multiple times on the same day but
        #Still allows for reminders or reoccurring tasks to be created on different days without being considered duplicates.

        seen_log = "seen_log.json"
        if os.path.exists(seen_log):
            with open(seen_log,"r") as s:
                seen = set((json.load(s)))
        else:
            HelperFunctions.initialise_json(seen_log)
            seen = set() 
            #Sets have a unique membership lookup time complexity of O(1), as they use a hash table to compare hashes of elements.
            #This makes them efficient to check for duplicates, as we can quickly determine if an element is already in the set or not.

        key = json.dumps(comparisonObject, sort_keys=True, default=str) 

        if key in seen: #Membership check
            return True #This will invalidate the task
        else:
            seen.add(key) 
            #Allows the task to be added while recording the task in the set for later comparison

        with open(seen_log, "w") as file:
            json.dump(list(seen), file, indent=4)
