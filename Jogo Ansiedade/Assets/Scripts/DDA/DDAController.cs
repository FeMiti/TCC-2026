using System;
using System.Collections;
using System.Threading.Tasks;
using UnityEngine;

public class DDAController : MonoBehaviour
{
    public static DDAController Instance;

    [SerializeField] private StartMenu menu;

    public int dificuldadeAtual;

    private Coroutine rotinaDDA;

    private const float DDAintervalo=7.5f;
    private const float LimiarSuperior=0.7f;
    private const float LimiarInferior=0.5f;

    public DDADados dados;
    private DDADados copiaDados;

    private int tasks_antes;
    private int tempo_antes;
    private float ansiedade_antes;

    private void Awake()
    {
        Instance=this;
    }

    private void Start()
    {
        if (DDAConnector.Instance.DDAligado)
        {
            dificuldadeAtual=1;

            dados.tarefas_restantes=TaskManager.Instance.allTasks.Count;
            dados.tempo_decorrido=0;
            dados.ansiedade=0;
            SetAntes();
        }
        else
        {
            dificuldadeAtual=GameSettings.difficulty;
            Debug.Log("DDA desligado");
        }
    }

    private void SetAntes()
    {
        tasks_antes=dados.tarefas_restantes;
        tempo_antes=dados.tempo_decorrido;
        ansiedade_antes=dados.ansiedade;
    }

    public void ErroIniciarDDA()
    {
        dificuldadeAtual=GameSettings.difficulty;
        Debug.LogError("DDA não iniciou.");
        menu.UpdateDDACarregando();
    }

    public void IniciarDDA()
    {
        if(rotinaDDA!=null)
            return;

        if (!DDAConnector.Instance.DDAPronto)
        {
            Debug.LogWarning("DDA ainda não pronto.");
            return;
        }

        menu.DDAiniciado=true;
        menu.UpdateDDACarregando();

        rotinaDDA=StartCoroutine(ExecutarDDA());
    }

    public void EncerrarDDA()
    {
        if(rotinaDDA==null)
            return;

        StopCoroutine(rotinaDDA);

        rotinaDDA=null;

        GameSettings.difficulty=1;
        menu.UpdateDDACarregando();
    }

    private IEnumerator ExecutarDDA()
    {
        while (true)
        {
            yield return new WaitForSeconds(DDAintervalo);

            dados.tarefas_concluidas_intervalo=tasks_antes-dados.tarefas_restantes;
            dados.tempo_intervalo=dados.tempo_decorrido-tempo_antes;
            dados.ansiedade_intervalo=dados.ansiedade-ansiedade_antes;
            copiaDados=dados;
            SetAntes();

            Task<DDAResultados> requisicao=DDAConnector.Instance.EnviarDados(copiaDados);

            float tempoEspera=0f;

            while (!requisicao.IsCompleted && tempoEspera<DDAintervalo)
            {
                tempoEspera+=Time.unscaledDeltaTime;
                yield return null;
            }

            if (!requisicao.IsCompleted)
            {
                Debug.LogError("Tempo limite de resposta do Python excedido.");
                DDAConnector.Instance.EncerrarPython();
                yield break;
            }

            if(requisicao.IsFaulted || requisicao.IsCanceled)
            {
                Debug.LogError("Falha ao obter previsão do DDA.");
                DDAConnector.Instance.EncerrarPython();
                yield break;
            }

            DDAResultados resultado=requisicao.Result;

            if(resultado==null || !string.IsNullOrEmpty(resultado.erro))
            {
                Debug.LogError("Não foi possível obter uma previsão válida.");

                if (!DDAConnector.Instance.DDAPronto)
                {
                    DDAConnector.Instance.EncerrarPython();
                    yield break;
                }

                continue;
            }

            AlterarDificuldade(resultado);
        }
    }

    private void AlterarDificuldade(DDAResultados resultado)
    {
        int decisao;

        if (resultado.probabilidade_vitoria > LimiarSuperior)
        {
            decisao=1;
        }
        else if (resultado.probabilidade_vitoria < LimiarInferior)
        {
            decisao=-1;
        }
        else
        {
            decisao=0;
        }

        dificuldadeAtual+=decisao;

        dificuldadeAtual=Math.Max(0,Math.Min(2,dificuldadeAtual));
    }
}