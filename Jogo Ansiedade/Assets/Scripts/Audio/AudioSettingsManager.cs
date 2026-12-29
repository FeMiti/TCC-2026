using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Audio;
using UnityEngine.Rendering;
using UnityEngine.UI;

public class AudioSettingsManager : MonoBehaviour
{

    [SerializeField] private AudioMixer mixer;

    private float volumeMaster;
    private int indexMaster;
    private float volumeMusic;
    private int indexMusic;
    private float volumeSFX;
    private int indexSFX;

    [SerializeField] private List<RawImage> master;
    [SerializeField] private List<RawImage> music;
    [SerializeField] private List<RawImage> sfx;

    private List<RawImage> currentList;
    private int currentIndex;

    // Start is called once before the first execution of Update after the MonoBehaviour is created
    void Start()
    {
        mixer.GetFloat("Master", out volumeMaster);
        indexMaster= (int)((volumeMaster+80)/10);
        mixer.GetFloat("Music", out volumeMusic);
        indexMusic= (int)((volumeMusic+80)/10);
        mixer.GetFloat("SFX", out volumeSFX);
        indexSFX= (int)((volumeSFX+80)/10);

        SetVolumeUI("Master");
        SetVolumeUI("Music");
        SetVolumeUI("SFX");
    }

    private void SetVolumeUI(string volume)
    {

        switch (volume)
        {
            case "Master":
                currentIndex=indexMaster;
                currentList=master;
                break;
            case "Music":
                currentIndex=indexMusic;
                currentList=music;
                break;
            case "SFX":
                currentIndex=indexSFX;
                currentList=sfx;
                break;
        }

        for(int i = 0; i < 10; i++)
        {
            if (currentIndex <= i)
            {
                currentList[i].color=Color.white;
            }
            else
            {
                currentList[i].color= new Color32(27,159,214,255);
            }
        }

        switch (volume)
        {
            case "Master":
                master=currentList;
                break;
            case "Music":
                music=currentList;
                break;
            case "SFX":
                sfx=currentList;
                break;
        }
    }

    public void AumentarVolume(string volume)
    {
        ChangeVolume(volume,true);
    }

    public void DiminuirVolume(string volume)
    {
        ChangeVolume(volume,false);
    }

    private void ChangeVolume(string volume, bool aumentar)
    {
        int negpos=aumentar?-1:1;
        float temp;

        switch (volume)
        {
            case "Master":
                indexMaster+=negpos;
                indexMaster=Math.Min(10,Math.Max(0,indexMaster));
                break;
            case "Music":
                indexMusic+=negpos;
                indexMusic=Math.Min(10,Math.Max(0,indexMusic));
                break;
            case "SFX":
                indexSFX+=negpos;
                indexSFX=Math.Min(10,Math.Max(0,indexSFX));
                break;
        }

        mixer.GetFloat(volume, out temp);
        temp=Math.Min(20,Math.Max(-80,temp+(negpos*10)));
        mixer.SetFloat(volume,temp);

        SetVolumeUI(volume);
    }
}