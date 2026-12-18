# Home Assistant and Zigbee2MQTT

Both controllers regulate the heating independently, even when Home Assistant
(HA) is offline. This package monitors the controllers, records measurements and
logs events. It sends no commands to the pump.

## Unit A over Wi-Fi

After the first USB installation, the network is unconfigured. Enter the complete
JSON object in the serial console. Replace the example values with your own
settings.

```json
{"network":{"ssid":"YOUR_WIFI","password":"YOUR_WIFI_PASSWORD","mqtt_uri":"mqtt://192.0.2.10:1883","mqtt_user":"termostat","mqtt_password":"YOUR_MQTT_PASSWORD"}}
```

Restart the unit on the bench to apply the network settings. Wi-Fi requires WPA2
or higher and a password of 8–63 characters. This version supports local `mqtt://`
connections only. It has no TLS or certificate provisioning. Use a trusted,
isolated IoT network and a broker account with an access control list. The device
stores credentials in local NVS with flash encryption disabled. It does not create
an open access point or print credentials in diagnostics.

| MQTT topic | Payload |
|---|---|
| `kamna/termostat/A/state` | JSON with local and peer temperatures, diagnostics and settings. QoS 1, no retain. |
| `kamna/termostat/A/peer_alarm` | **Separate channel** with `ON` / `OFF` for a fault in monitoring unit B |
| `kamna/termostat/A/event` | Snapshot when the fault mask changes and Wi-Fi can deliver the event |
| `kamna/termostat/A/availability` | Retained last will (LWT) of `offline`, then `online` on connection |
| `kamna/termostat/A/ack` | Decimal sequence number acknowledged by HA, no retain |

An access point and broker connection alone cannot confirm delivery to HA.
Unit A waits for the sequence number of the specific message it sent. It ignores
retained acknowledgements (ACKs), stale replies, duplicates and mismatches.
If Wi-Fi fails, A continues local control. Unit B reports A's temperature and
delivery failure over Zigbee.

## Unit B over Zigbee

1. Place `esp-termostat.mjs` in the Zigbee2MQTT `external_converters` directory.
   Newer versions may require `enable_external_js`. Follow the
   [Zigbee2MQTT instructions](https://www.zigbee2mqtt.io/advanced/more/external_converters.html).
2. Restart or reload Zigbee2MQTT, enable joining and power on the C6. The device
   identifies itself as **ESP-TERMOSTAT-1**, manufacturer `Jiri DIY`, and works as
   a Zigbee router. The C6 joins your existing coordinator and network.
3. Set its `friendly_name` to **kamna_b**. Messages arrive on
   `zigbee2mqtt/kamna_b` and commands go to `zigbee2mqtt/kamna_b/set`.
4. Set `retain: false` for this device. Set `cache_state_send_on_startup: false`
   in the global `advanced` section to prevent Zigbee2MQTT from republishing stale
   cached data on startup. This setting affects all devices. See the
   [Zigbee2MQTT configuration reference](https://www.zigbee2mqtt.io/guide/configuration/all-settings.html).
   Check for fresh messages at regular intervals. An old retained message cannot
   establish that the device is online.
5. The C6 uses the standard temperature cluster and a custom cluster, 0xFC10.
   Attribute 0 holds a 68-byte binary snapshot. Attribute 1 accepts a uint32
   `delivery_ack` from HA. The converter produces JSON similar to the Wi-Fi
   payload and also exposes individual entities for discovery.

The Zigbee firmware stores pairing information in persistent flash partitions.
It retries network steering after a failed connection and rejoins after a leave
notification. The `link` field indicates network membership. Missing application
ACKs are a more reliable indication of coordinator loss than this field alone.

**Interoperability across coordinator, Zigbee2MQTT and ESP Zigbee SDK versions
requires physical testing.** The supplied converter has passed tests with binary
vectors. Pairing and live data transfer remain part of acceptance testing.

## Install the Home Assistant package

Copy `termostat.yaml` to `packages/termostat.yaml`. If this is your first package,
merge the following setting into the existing `homeassistant` section. Keep only
one `homeassistant` key.

```yaml
homeassistant:
  packages: !include_dir_named packages
```

Check the HA configuration before restarting. The package provides four
independent temperature entities (A and B over each route), monitoring for each
route and peer board, diagnostics with all JSON attributes, ACKs for each route
and Logbook entries for changes. Home Assistant Recorder stores states by default.
Verify that the entities are included. Installation is manual.

## Interpret delivery faults

With the cable working, a Zigbee failure produces `peer.ha_delivery=false` in
A's message. A Wi-Fi failure produces the same field in B's message. This indicates
a failure somewhere along the delivery route, which includes the radio, access
point, coordinator, Zigbee2MQTT, broker, HA and ACK automation. **The flag alone
cannot identify a physical radio failure.** Loss of UART communication indicates
an unavailable peer board or cable. It cannot establish that the processor failed.

After startup, OwnRoute/PeerRoute remain visible until HA returns an ACK. Install
the ACK automations as part of the package. Circulation continues if HA fails.
If both radio routes fail, neither can deliver an alarm to HA. Use an independent
local alarm and hardware protection. Both radio networks share the 2.4 GHz band.

For maintenance, check the current mask and the `fault_events`, `last_fault` and
`boot` diagnostic attributes. The counter can reveal a transition that happened
while live logging was unavailable. It does not provide a complete, persistent
offline event history.
