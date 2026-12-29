using System;
using System.Collections;
using UnityEngine;
using UnityEngine.Networking;

namespace SmartPark.VR.MetaQuest
{
    public class MetaQuestApiService : MonoBehaviour
    {
        private const string BASE_URL = "http://127.0.0.1:5000/api";

        public IEnumerator GetQuestSlots(string buildingId, Action<string> onSuccess, Action<string> onError)
        {
            string url = string.Format("{0}/slots/{1}", BASE_URL, buildingId);
            using (UnityWebRequest www = UnityWebRequest.Get(url))
            {
                yield return www.SendWebRequest();

                if (www.result == UnityWebRequest.Result.Success)
                {
                    onSuccess?.Invoke(www.downloadHandler.text);
                }
                else
                {
                    onError?.Invoke(www.error);
                }
            }
        }
    }
}
