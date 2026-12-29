namespace SmartParkDesktop.Models
{
    public class Reservation
    {
        public string Id { get; set; }
        public string BuildingId { get; set; }
        public string BuildingName { get; set; }
        public string SlotId { get; set; }
        public string VehicleSize { get; set; }
        public string Plate { get; set; }
        public string QrCodePayload { get; set; }
    }
}
