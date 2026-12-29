using System;
using UnityEngine;

namespace SmartPark.VR.MetaQuest
{
    public class MetaQuestVRManager : MonoBehaviour
    {
        public MetaQuestApiService apiService;

        private void Start()
        {
            Debug.Log("[Meta Quest VR] Initializing Meta OpenXR / OVRPlugin Hand Tracking SDK...");
            LoadQuestDigitalTwin("A");
        }

        public void LoadQuestDigitalTwin(string buildingId)
        {
            if (apiService == null) return;

            StartCoroutine(apiService.GetQuestSlots(buildingId, (json) =>
            {
                Debug.Log(string.Format("[Meta Quest VR] 3D Mesh Rendered for Building {0}: {1}", buildingId, json));
            }, (err) =>
            {
                Debug.LogWarning("[Meta Quest VR Error] " + err);
            }));
        }

        public void OnMetaHandPinchSelectSlot(string slotId)
        {
            Debug.Log(string.Format("[Meta Quest Hand Tracking] Driver pinched slot bay: {0}", slotId));
        }
    }
}
