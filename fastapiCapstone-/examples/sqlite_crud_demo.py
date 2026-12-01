from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import URL, create_engine, select
from sqlalchemy.orm import Session

from app.db.database import Base
from app.db.models import DeviceRow


def main() -> None:
	with TemporaryDirectory(prefix="netpulse-crud-") as directory:
		database_path = Path(directory) / "demo.db"
		engine = create_engine(URL.create("sqlite", database=str(database_path)))
		try:
			Base.metadata.create_all(bind=engine)
			with Session(engine) as session:
				device = DeviceRow(
					device_id="demo-router",
					name="Demo router",
					device_type="router",
					ip_address="192.0.2.1",
					status="online",
				)
				session.add(device)
				session.commit()
				print(f"Create: added {device.device_id} with status {device.status}.")

				device = session.scalars(
					select(DeviceRow).where(DeviceRow.device_id == "demo-router")
				).one()
				print(f"Read: found {device.device_id} at {device.ip_address}.")

				device.status = "offline"
				session.commit()
				print(f"Update: changed {device.device_id} to {device.status}.")

				session.delete(device)
				session.commit()
				deleted = session.get(DeviceRow, "demo-router") is None
				if not deleted:
					raise RuntimeError("Demo device was not deleted")
				print("Delete: removed demo-router from the temporary database.")
		finally:
			engine.dispose()


if __name__ == "__main__":
	main()
