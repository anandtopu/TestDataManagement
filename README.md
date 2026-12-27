# Test Data Generator for MySQL

## Overview

This project is a Python package that generates random data for a MySQL database. It uses the Faker library to generate the data and the mysql-connector-python library to interact with the database.
## Installation

1. Clone the repository.
2. Create a virtual environment and activate it.
3. Install the dependencies:

pip install -r requirements.txt

## Usage

1. Update the `config/config.ini` file with your database credentials.
2. Run the data generation script:

## Testing

Run the tests using:
python -m unittest discover tests


## Generate data on-demand
python cli.py --config path/to/config.ini --generate offices,employees --count 50

# To use the DataGenerator class in another project:
```python
from my_project.src import DataGenerator, DatabaseManager, read_config

def main():
    config = read_config('path/to/config.ini')
    db_manager = DatabaseManager(
        host=config['database']['host'],
        user=config['database']['user'],
        password=config['database']['password'],
        database=config['database']['database']
    )
    data_generator = DataGenerator(db_manager)
    data_generator.generate_data_for_table('offices', count=50)

if __name__ == "__main__":
    main()
```

# To Run the DataGenerator in a Java Project:
```java
import java.io.BufferedReader;
import java.io.InputStreamReader;

public class DataGeneratorCaller {
    public static void main(String[] args) {
        try {
            // Define the command to run the Python script
            String[] command = {
                "python",
                "path/to/your/project/src/cli.py",
                "--config", "path/to/config.ini",
                "--generate", "offices,employees",
                "--count", "50"
            };

            // Create a ProcessBuilder
            ProcessBuilder processBuilder = new ProcessBuilder(command);

            // Start the process
            Process process = processBuilder.start();

            // Read the output from the process
            BufferedReader reader = new BufferedReader(new InputStreamReader(process.getInputStream()));
            String line;
            while ((line = reader.readLine()) != null) {
                System.out.println(line);
            }

            // Wait for the process to complete
            int exitCode = process.waitFor();
            System.out.println("Exited with code: " + exitCode);

        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}
```

# Integrate datagenerator with JMeter
To integrate the data generator with JMeter, you can use the JSR223 Sampler to execute the Python script from within a JMeter test plan. Here are the steps to achieve this:  
1. Ensure the Python script is executable: Make sure your Python script (e.g., cli.py) is executable and can be run from the command line.  
2. Install Jython: JMeter uses Jython to execute Python scripts. Download Jython and place the jython-standalone.jar file in the lib directory of your JMeter installation.  
3. Add a JSR223 Sampler: In your JMeter test plan, add a JSR223 Sampler to execute the Python script.  
4. Configure the JSR223 Sampler: Use the following script in the JSR223 Sampler to call the Python script.  
Here is an example of how to configure the JSR223 Sampler:

```java
import java.io.BufferedReader;
import java.io.InputStreamReader;

// Define the command to run the Python script
String[] command = [
    "python",
    "path/to/your/project/src/cli.py",
    "--config", "path/to/config.ini",
    "--generate", "offices,employees",
    "--count", "50"
];

// Create a ProcessBuilder
ProcessBuilder processBuilder = new ProcessBuilder(command);

// Start the process
Process process = processBuilder.start();

// Read the output from the process
BufferedReader reader = new BufferedReader(new InputStreamReader(process.getInputStream()));
String line;
while ((line = reader.readLine()) != null) {
    log.info(line);
}

// Wait for the process to complete
int exitCode = process.waitFor();
log.info("Exited with code: " + exitCode);
```
Explanation:
* Command Array: The command array contains the command to run the Python script along with its arguments.
* ProcessBuilder: The ProcessBuilder is used to create and start the process.
* Output Reading: The output from the Python script is read using a BufferedReader.
* Process Completion: The waitFor method waits for the process to complete and logs the exit code.

Steps in JMeter:
1. Open JMeter and create a new test plan.
2. Add a Thread Group to the test plan.
3. Add a JSR223 Sampler to the Thread Group.
4. Set the language of the JSR223 Sampler to "groovy".
5. Copy and paste the above script into the JSR223 Sampler's script area.
6. Save and run your test plan.
7. This setup will allow JMeter to execute the data generation script as part of your test plan, enabling integration with your data generation project.

# Schedule data generation with Apache Airflow
_Complete the prerequisites for Apache Airflow installation._

Deploy the DAG:
1. Save the data_generation_dag.py file in the dags folder of your Airflow installation.
2. Start the Airflow scheduler and web server to see and manage your DAG.
3. This setup will ensure that your data generation script runs every two weeks on Sunday using Apache Airflow.

## Related projects

- [synthgen](https://github.com/anandtopu/synthgen-synthic-data): synthetic data for Databricks pipelines
- [Data Validation Framework](https://github.com/anandtopu/data-validation-framework): validate and reconcile data migrations
