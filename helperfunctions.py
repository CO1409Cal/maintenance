import datetime
import json
import os



class HelperFunctions:
    #Helper functions
    #------------------------------------------------------------#
    #Files
    global nextid
    nextid = 0 

    @staticmethod #Static methods don't inherit any data from the class, meaning they can be used by other functions in the same class without needing self.
    def initialiseJSON(filename): #Creates an empty JSON file if one doesn't exist
        if not os.path.exists(filename) or os.path.getsize(filename) == 0:
            with open(filename, "w") as f:
                json.dump([], f, indent=4)

    @staticmethod    
    def writeToFile(data,filename,Isjson="yes"): #Handles writing data to files
        if Isjson == "yes": #If the filewrite is to json
            HelperFunctions.toJson(data,filename) 
            #This function creates valid syntax for JSON from pydantic objects

        if Isjson == "no":
            with open(filename,"a+") as file:

                jsondata = json.dumps(data, indent=4)
                file.write(jsondata)

    @staticmethod
    def toDict(data): 
            return json.loads(data)

    @staticmethod
    def readFile(filename): # Open and reads a file then returns a dict of the data
        try:
            with open(filename,"r") as file: 
                # Python automatically closes the file after its out of scope
                data = file.read()
                data = HelperFunctions.toDict(data)
            return data 
        except FileNotFoundError as fe:
            if filename == "maintenance.json":
                with open(filename,"w") as file:
                    file.write("[")
            

           
    #JSON FILES
    #------------------------------------------------------------#
    @staticmethod
    def toJson(data,filename): #Provides better and valid formatting when writing to JSON files
        HelperFunctions.initialiseJSON(filename)
        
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
    #Misc

        #------------------------------------------------------------#

    @staticmethod
    def findNextID(filename):
        machines = HelperFunctions.readFile(filename) 
        global nextid #calls variable into scope

        if filename == "machines.json": # Different files need different parsing
            for machine in machines: 
                #For every machine JSON object in machines

                for log in machine["maintenanceLog"].values(): 
                    # For every log in a machine, get their values.

                    if log["id"] > nextid: # If the log Id is bigger
                        nextid = log["id"] #Set next id to the same
                        
        elif filename == "maintenance.json" and nextid == 0:
            try:
                for task in machines:
                    if task["maintenanceId"] > nextid:
                        nextid = task["maintenanceId"]
            except TypeError:
                nextid += 1
                return nextid 
        elif nextid == 0:
            print("Invalid filename provided. Please use 'machines.json' or 'maintenance.json'.")
            return None
        else:
            nextid += 1
            return nextid
        nextid += 1 #todo: Implement binary search
        return nextid

    @staticmethod
    def resetIdCount(): #If a file is deleted the count for the next id needs to restart
        global nextid
        nextid = 0


    def reinput(datatype,datainput, default=None, check=None):  #Re-prompts until input is valid
        while True:
            raw = input(datainput).strip() 
            if not raw: #Blank keeps the default if one was given 
                if default is not None: return default
                print("Input cannot be blank"); continue
            value = HelperFunctions.validateinput(datatype, raw) #Prints its own error and returns None if invalid
            if value is None:
                continue
            try:
                return check(value) if check else value
            except ValueError as e: 
                print(f"Invalid input: {e}")


    @staticmethod
    def validateinput(datatype, datainput): #General validation function to keep main clean of excessive validation repitition
        match datatype:
            case "int":
                try: return int(datainput)
                except ValueError:
                    print("Invalid input. Please enter a valid integer.")
                    return None
            case "float":
                try: return float(datainput)
                except ValueError:
                    print("Invalid input. Please enter a valid float.")
                    return None
            case "str":
                try: return str(datainput)
                except ValueError:
                    print("Invalid input. Please enter a valid string.") 
                return None
            case "dict":
                try: return dict(datainput)
                except ValueError:
                    print("Invalid input. Please enter a valid dictionary.")
                    return None
            case "date":
                try: return str(datetime.datetime.strptime(datainput, "%Y-%m-%d").date())
                except ValueError:
                    print("Invalid date. Please use YYYY-MM-DD.")
                    return None
            case _:
                print("Invalid type specified. Please use 'int', 'float', 'str', or 'dict'.")
                return None



    @staticmethod
    def checkForDuplicates(newObject):
        if hasattr(newObject, "model_dump"): #Checks If object is pydantic model
            comparisonObject = newObject.model_dump()
             #Converts to dict
        else:
            comparisonObject = newObject 
            #else it stays the same as it was already a dict

        comparisonObject.pop("maintenanceId", None)
         #We don't want to compare the maintenanceId as it is unique and will always be different for each task.
        #If a task is the same but created on a different day, it won't be considered a duplicate. This stops the same task being created multiple times on the same day but
        #Still allows for reminders or reoccurring tasks to be created on different days without being considered duplicates.

        seenLog = "seenLog.json"
        if os.path.exists(seenLog):
            with open(seenLog,"r") as s:
                seen = set((json.load(s)))
        else:
            HelperFunctions.initialiseJSON(seenLog)
            seen = set() 
            #Sets have a unique membership lookup time complexity of O(1), as they use a hash table to compare hashes of elements.
            #This makes them efficient to check for duplicates, as we can quickly determine if an element is already in the set or not.

        key = json.dumps(comparisonObject, sort_keys=True, default=str) 

        if key in seen: #Membership check
            return True #This will invalidate the task
        else:
            seen.add(key) 
            #Allows the task to be added while recording the task in the set for later comparison

        with open(seenLog, "w") as file:
            json.dump(list(seen), file, indent=4)
