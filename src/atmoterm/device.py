import asyncio
import logging
from asyncio import Event, Queue
from collections.abc import Callable

from atmotube import (
    AtmotubeProBLEAdvertising,
    AtmotubeProBLEScanResponse,
    ble_callback_wrapper,
)
from atmotube.ble import AtmotubeProBLE_CONSTS
from bleak import BleakScanner
from bleak.args.bluez import BlueZScannerArgs, OrPattern
from bleak.assigned_numbers import AdvertisementDataType


async def collect_data(queue: Queue, stop_event: Event, mode: str = "active") -> None:
    async def queue_cb(device, packet) -> None:
        if device.name == "ATMOTUBE":
            await queue.put(packet)

    blz_args = BlueZScannerArgs(or_patterns = [
            OrPattern(0, 
                      AdvertisementDataType.MANUFACTURER_SPECIFIC_DATA, 
                      AtmotubeProBLE_CONSTS.MANUFACTURER_DATA_ID.to_bytes(2))
            ])

    ble_cb = ble_callback_wrapper(queue_cb)
    async with BleakScanner(ble_cb, bluez = blz_args, scanning_mode = mode):
        await stop_event.wait()


def process_queue_factory(logger: logging.Logger) -> Callable:
    async def process_queue(queue: Queue) -> None:
        while True:
            packet = await queue.get()
            match packet:
                case AtmotubeProBLEAdvertising():
                    logger.info(f"Advertising Packet - {packet!s}")
                case AtmotubeProBLEScanResponse():
                    logger.info(f"Scan Response Packet - {packet!s}")
                case _:
                    logger.info("Unknown packet type")
            queue.task_done()

    return process_queue


async def main(logger: logging.Logger, collection_time: int) -> None:
    queue = Queue()
    stop_event = Event()
    process_queue = process_queue_factory(logger)
    collector = asyncio.create_task(collect_data(queue,stop_event))
    processor = asyncio.create_task(process_queue(queue))
    await asyncio.sleep(collection_time)
    stop_event.set()
    await collector
    await queue.join()
    processor.cancel()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger("AtmoTermLogger")
    logger.setLevel(logging.INFO)
    asyncio.run(main(logger, 10))
