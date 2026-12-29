namespace SmartParkDesktop.Models
{
    public class ParkingHub
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public string Tag { get; set; }
        public double Distance { get; set; }
        public int Duration { get; set; }
        public int CompatibleAvailable { get; set; }
    }
}
