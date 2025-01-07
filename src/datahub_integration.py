# datahub_integration.py
from datahub.emitter.mce_builder import make_dataset_urn
from datahub.emitter.rest_emitter import DatahubRestEmitter
from datahub.metadata.schema_classes import MetadataChangeEventClass, DatasetSnapshotClass, DatasetPropertiesClass

def publish_metadata():
    # Initialize the DataHub emitter with the correct server URL
    emitter = DatahubRestEmitter("http://localhost:9002")  # Replace with your DataHub server URL

    # Create a dataset URN
    dataset_urn = make_dataset_urn(platform="mysql", name="my_project_database", env="PROD")

    # Create dataset properties
    dataset_properties = DatasetPropertiesClass(
        name="My Project Database",
        description="A database for my project",
        customProperties={"owner": "anandtopu"}
    )

    # Create dataset snapshot
    dataset_snapshot = DatasetSnapshotClass(
        urn=dataset_urn,
        aspects=[dataset_properties]
    )

    # Create metadata change event
    mce = MetadataChangeEventClass(
        proposedSnapshot=dataset_snapshot
    )

    # Emit the metadata event to DataHub
    emitter.emit_mce(mce)

if __name__ == "__main__":
    publish_metadata()