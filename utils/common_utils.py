import os
import csv


def write_to_csv(data, filename, fieldnames):
    """
    Write data to a CSV file.
    """
    # Ensure the output\data directory exists at the project root level
    project_root = os.path.dirname(os.path.dirname(__file__))
    output_dir = os.path.join(project_root, 'output', 'data')
    os.makedirs(output_dir, exist_ok=True)

    # Construct the full path for the CSV file
    file_path = os.path.join(output_dir, filename)

    with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

def generate_html_report(stats):
    """
    Generate an HTML report displaying the test data generation statistics.
    """
    html_content = f"""
    <html>
    <head>
        <title>Data Generation Report</title>
    </head>
    <body>
        <h1>Data Generation Report</h1>
        <table border="1">
            <tr>
                <th>Data Type</th>
                <th>Count</th>
            </tr>
            <tr>
                <td>Offices</td>
                <td>{stats['offices']}</td>
            </tr>
            <tr>
                <td>Employees</td>
                <td>{stats['employees']}</td>
            </tr>
            <tr>
                <td>Product Lines</td>
                <td>{stats['product_lines']}</td>
            </tr>
            <tr>
                <td>Products</td>
                <td>{stats['products']}</td>
            </tr>
            <tr>
                <td>Customers</td>
                <td>{stats['customers']}</td>
            </tr>
            <tr>
                <td>Orders</td>
                <td>{stats['orders']}</td>
            </tr>
        </table>
    </body>
    </html>
    """
    project_root = os.path.dirname(os.path.dirname(__file__))
    output_dir = os.path.join(project_root, 'output')
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "data_generation_report.html")
    with open(output_file, "w") as file:
        file.write(html_content)