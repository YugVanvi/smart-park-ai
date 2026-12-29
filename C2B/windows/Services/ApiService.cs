using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Text;
using System.Web.Script.Serialization;
using SmartParkDesktop.Models;

namespace SmartParkDesktop.Services
{
    public class ApiService
    {
        private const string BaseUrl = "http://127.0.0.1:5000/api";
        private static readonly JavaScriptSerializer serializer = new JavaScriptSerializer();

        public static List<ParkingHub> FetchStatus(string vehicleSize)
        {
            var hubs = new List<ParkingHub>();
            try
            {
                string url = string.Format("{0}/status?size={1}", BaseUrl, vehicleSize);
                var request = (HttpWebRequest)WebRequest.Create(url);
                request.Method = "GET";
                request.Timeout = 3000;

                using (var response = (HttpWebResponse)request.GetResponse())
                using (var stream = response.GetResponseStream())
                using (var reader = new StreamReader(stream))
                {
                    string json = reader.ReadToEnd();
                    var dict = serializer.Deserialize<Dictionary<string, object>>(json);
                    
                    if (dict != null && dict.ContainsKey("success") && Convert.ToBoolean(dict["success"]))
                    {
                        var buildings = dict["buildings"] as Dictionary<string, object>;
                        if (buildings != null)
                        {
                            foreach (var kvp in buildings)
                            {
                                var b = kvp.Value as Dictionary<string, object>;
                                if (b != null)
                                {
                                    hubs.Add(new ParkingHub
                                    {
                                        Id = kvp.Key,
                                        Name = Convert.ToString(b["name"]),
                                        Tag = Convert.ToString(b["tag"]),
                                        Distance = Convert.ToDouble(b["distance"]),
                                        Duration = Convert.ToInt32(b["duration"]),
                                        CompatibleAvailable = Convert.ToInt32(b["compatible_available"])
                                    });
                                }
                            }
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine("[API ERROR] " + ex.Message);
            }
            return hubs;
        }

        public static Reservation ReserveSlot(string buildingId, string slotId, string vehicleSize, string plate)
        {
            try
            {
                string url = string.Format("{0}/reserve", BaseUrl);
                var request = (HttpWebRequest)WebRequest.Create(url);
                request.Method = "POST";
                request.ContentType = "application/json";
                request.Timeout = 4000;

                var payload = new Dictionary<string, string>
                {
                    { "building_id", buildingId },
                    { "slot_id", slotId },
                    { "vehicle_size", vehicleSize },
                    { "plate", plate }
                };

                string jsonPayload = serializer.Serialize(payload);
                byte[] bytes = Encoding.UTF8.GetBytes(jsonPayload);

                using (var stream = request.GetRequestStream())
                {
                    stream.Write(bytes, 0, bytes.Length);
                }

                using (var response = (HttpWebResponse)request.GetResponse())
                using (var stream = response.GetResponseStream())
                using (var reader = new StreamReader(stream))
                {
                    string resJson = reader.ReadToEnd();
                    var dict = serializer.Deserialize<Dictionary<string, object>>(resJson);

                    if (dict != null && dict.ContainsKey("success") && Convert.ToBoolean(dict["success"]))
                    {
                        var resDict = dict["reservation"] as Dictionary<string, object>;
                        if (resDict != null)
                        {
                            return new Reservation
                            {
                                Id = Convert.ToString(resDict["id"]),
                                BuildingId = Convert.ToString(resDict["building_id"]),
                                BuildingName = Convert.ToString(resDict["building_name"]),
                                SlotId = Convert.ToString(resDict["slot_id"]),
                                VehicleSize = Convert.ToString(resDict["vehicle_size"]),
                                Plate = Convert.ToString(resDict["plate"]),
                                QrCodePayload = Convert.ToString(resDict["qr_code_payload"])
                            };
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine("[RESERVE ERROR] " + ex.Message);
            }
            return null;
        }
    }
}
