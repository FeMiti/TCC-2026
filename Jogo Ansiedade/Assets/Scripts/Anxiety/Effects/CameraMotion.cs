using System;
using System.Collections;
using UnityEngine;

public class CameraMotion : MonoBehaviour
{

    [SerializeField] private Transform mainCamera;

    private Coroutine rotinaTontura;

    [SerializeField] private float amplitude=2f;
    [SerializeField] private float frequencia=0.5f;

    public void IniciarTontura()
    {
        if(rotinaTontura!=null || !GameSettings.anxietyEffects)
            return;

        rotinaTontura=StartCoroutine(OscilarCamera());
    }

    private IEnumerator OscilarCamera()
    {
        float tempo=0f;

        Quaternion rotacaoInicial=mainCamera.localRotation;

        while (true)
        {
            tempo+=Time.deltaTime;

            float angulo=(float)(amplitude *Math.Sin(2f*Math.PI*frequencia*tempo));

            mainCamera.localRotation=rotacaoInicial*Quaternion.Euler(0f,0f,angulo);

            yield return null;
        }
    }

    public void EncerrarTontura()
    {
        if(rotinaTontura==null || !GameSettings.anxietyEffects)
            return;

        StopCoroutine(rotinaTontura);
        rotinaTontura=StartCoroutine(RetornarCamera());
    }

    private IEnumerator RetornarCamera()
    {
        Quaternion rotacaoInicial=mainCamera.localRotation;
        Quaternion rotacaoFinal=Quaternion.identity;

        float tempo=0f;
        float duracao=0.5f;

        while (tempo < duracao)
        {
            tempo+=Time.deltaTime;

            mainCamera.localRotation=Quaternion.Slerp(rotacaoInicial,rotacaoFinal,tempo/duracao);

            yield return null;
        }

        mainCamera.localRotation=rotacaoFinal;
        rotinaTontura=null;
    }
}
