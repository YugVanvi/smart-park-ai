using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Web.Script.Serialization;

namespace SmartPark.VR.Services
{
    public class VRApiService
    {
        private const string BaseUrl = "http://127.0.0.1:5000/api";
        private static readonly JavaScriptSerializer serializer = new JavaScriptSerializer();

        public static Dictionary<string, object> FetchBuildingSlots(string buildingId)
        {
            try
            {
                string url = string.Format("{0}/slots/{1}", BaseUrl, buildingId);
                var request = (HttpWebRequest)WebRequest.Create(url);
                request.Method = "GET";
                request.Timeout = 3000;

                using (var response = (HttpWebResponse)request.GetResponse())
                using (var stream = response.GetResponseStream())
                using (var reader = new StreamReader(stream))
                {
                    string json = reader.ReadToEnd();
                    return serializer.Deserialize<Dictionary<string, object>>(json);
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine("[VR API ERROR] " + ex.Message);
            }
            return null;
        }

        public static bool ReserveVRSlot(string buildingId, string slotId, string vehicleSize, string plate)
        {
            try
            {
                string url = string.Format("{0}/reserve", BaseUrl);
                var request = (HttpWebRequest)WebRequest.Create(url);
                request.Method = "POST";
                request.ContentType = "application/json";
                request.Timeout = 3000;

                var payload = new Dictionary<string, string>
                {
                    { "building_id", buildingId },
                    { "slot_id", slotId },
                    { "vehicle_size", vehicleSize },
                    { "plate", plate }
                };

                string json = serializer.Serialize(payload);
                byte[] bytes = System.Text.Encoding.UTF8.GetBytes(json);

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
                    return dict != null && dict.ContainsKey("success") && Convert.ToBoolean(dict["success"]);
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine("[VR RESERVE ERROR] " + ex.Message);
            }
            return false;
        }
    }
}
