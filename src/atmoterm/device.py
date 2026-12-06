from asyncio import Queue, Event
from atmotube import (AtmotubeBLEPacket,
                      AtmotubeProBLEAdvertising,
                      AtmotubeProBLEScanResponse,
                      ble_callback_wrapper)
from atmotube.ble import AtmotubeProBLE_CONSTS
from bleak import BleakScanner
from bleak.assigned_numbers import AdvertisementDataType
from bleak.args.bluez import OrPattern, BlueZScannerArgs

import asyncio
import logging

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


async def process_queue(queue: Queue) -> None:
    while True:
        packet = await queue.get()
        match packet:
            case AtmotubeProBLEAdvertising():
                logging.info(f"Advertising Packet - {str(packet)}")
            case AtmotubeProBLEScanResponse():
                logging.info(f"Scan Response Packet - {str(packet)}")
            case _:
                logging.info("Unknown packet type")
        queue.task_done()


async def main(collection_time: int) -> None:
    queue = Queue()
    stop_event = Event()
    collector = asyncio.create_task(collect_data(queue,stop_event))
    processor = asyncio.create_task(process_queue(queue))
    await asyncio.sleep(collection_time)
    stop_event.set()
    await collector
    await queue.join()
    processor.cancel()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main(10))
