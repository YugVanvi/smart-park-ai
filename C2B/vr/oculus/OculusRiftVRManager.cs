using System;
using UnityEngine;

namespace SmartPark.VR.Oculus
{
    public class OculusRiftVRManager : MonoBehaviour
    {
        public OculusApiService apiService;

        private void Start()
        {
            Debug.Log("[Oculus PC-VR] Initializing Oculus Rift / Touch Controller SDK...");
            LoadOculusGarage("A");
        }

        public void LoadOculusGarage(string buildingId)
        {
            if (apiService == null) return;

            StartCoroutine(apiService.GetOculusSlots(buildingId, (json) =>
            {
                Debug.Log(string.Format("[Oculus PC-VR] Supersampled 3D Mesh Rendered: {0}", json));
            }, (err) =>
            {
                Debug.LogWarning("[Oculus PC-VR Error] " + err);
            }));
        }

        public void OnOculusTouchTriggerSelect(string slotId)
        {
            Debug.Log(string.Format("[Oculus Touch Controller] Driver selected slot bay: {0}", slotId));
        }
    }
}
