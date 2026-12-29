namespace SmartPark.AR.Models
{
    public class ARSlotWaypoint
    {
        public string SlotId { get; set; }
        public string BuildingId { get; set; }
        public string Size { get; set; }
        public string Status { get; set; }
        public float Latitude { get; set; }
        public float Longitude { get; set; }
        public float Altitude { get; set; }
    }
}
