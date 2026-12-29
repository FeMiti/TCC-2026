using UnityEditor;
using UnityEngine;

public class MenuCamera : MonoBehaviour
{
    public static MenuCamera Instance;
    [SerializeField] private Camera[] cameras;

    private void Awake()
    {
        Instance=this;
    }

    // Start is called once before the first execution of Update after the MonoBehaviour is created
    void Start()
    {
        ChangeCamera(0);
    }

    public void ChangeCamera(int index)
    {
        for(int i = 0; i < cameras.Length; i++)
        {
            cameras[i].gameObject.SetActive(i==index);
        }
    }
}
