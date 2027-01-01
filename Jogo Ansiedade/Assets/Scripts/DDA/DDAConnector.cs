using System;
using System.Data.Common;
using System.Diagnostics;
using System.Dynamic;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;

public class DDAConnector : MonoBehaviour
{
    public static DDAConnector Instance;

    private Process processoPython;

    [Header("Config")]
    [SerializeField] private string executavelPython="python";

    private string caminhoScript;

    public bool DDAligado=true;

    public bool DDAPronto {get; private set; }=false;

    private TaskCompletionSource<string> respostaPendente;

    private readonly object travaResposta=new object();

    private void Awake()
    {
        Instance=this;

        if (GameSettings.difficulty != 3)
        {
            DDAligado=false;
            return;
        }

        caminhoScript=Path.Combine(
            Application.streamingAssetsPath,
            "Integracao_DDA",
            "servidor_dda.py"
        );

        IniciarPython();
    }

    private void IniciarPython()
    {
        if (!File.Exists(caminhoScript))
        {
            UnityEngine.Debug.LogError(
                "Não foi possível encontrar o servidor Python: " + caminhoScript
            );

            return;
        }

        ProcessStartInfo configuracao=new ProcessStartInfo();

        configuracao.FileName=executavelPython;
        configuracao.Arguments="\"" + caminhoScript + "\"";
        configuracao.WorkingDirectory=Path.GetDirectoryName(caminhoScript);

        configuracao.UseShellExecute=false;
        configuracao.CreateNoWindow=true;

        configuracao.RedirectStandardInput=true;
        configuracao.RedirectStandardOutput=true;
        configuracao.RedirectStandardError=true;

        processoPython=new Process();
        processoPython.StartInfo=configuracao;

        processoPython.ErrorDataReceived += (sender, args) =>
        {
            if (!string.IsNullOrEmpty(args.Data))
            {
                UnityEngine.Debug.LogWarning("[Python] "+args.Data);
            }
        };

        processoPython.Start();
        processoPython.BeginErrorReadLine();

        _=AguardarInicializacao();

        UnityEngine.Debug.Log("Servidor Python iniciado!");
    }

    private async Task AguardarInicializacao()
    {
        try{

            UnityEngine.Debug.Log("Aguardando confirmação do Python...");

            string mensagem = await Task.Run(
                    () => processoPython.StandardOutput.ReadLine()
                );

            UnityEngine.Debug.Log("Mensagem recebida: " + mensagem);

            if (string.IsNullOrEmpty(mensagem))
            {
                UnityEngine.Debug.LogError(
                    "Python encerrou antes de confirmar."
                );

                return;
            }

            PythonMessage resposta=JsonUtility.FromJson<PythonMessage>(mensagem);

            UnityEngine.Debug.Log("Status recebido: " + resposta.status);

            if (resposta.status == "ready")
            {
                DDAPronto=true;
                UnityEngine.Debug.Log("DDA carregado e pronto.");

                DDAController.Instance.IniciarDDA();

                _=LerRespostasPython();
            }
        }
        catch(Exception erro){
            UnityEngine.Debug.LogError(
                "Erro ao verificar inicialização do DDA: " + erro.Message
                );
            
            DDAController.Instance.ErroIniciarDDA();
        }
    }

    private Task LerRespostasPython()
    {
        Process processo=processoPython;

        return Task.Run(() =>
        {
            try{
                while (!processo.HasExited)
                {
                    string mensagem=processo.StandardOutput.ReadLine();

                    if(mensagem==null)
                        return;

                    TaskCompletionSource<string> tarefa;

                    lock (travaResposta)
                    {
                        tarefa=respostaPendente;
                        respostaPendente=null;
                    }

                    if(tarefa!=null)
                        tarefa.TrySetResult(mensagem);
                    else
                        UnityEngine.Debug.LogWarning("[Python] Resposta recebida sem solicitação pendente: " + mensagem);
                }
            }
            catch(Exception erro)
            {
                UnityEngine.Debug.LogWarning(
                    "Erro durante a leitura do Python: " + erro.Message
                );
            }
            finally
            {
                DDAPronto=false;

                InterromperRespostaPendente();
            }
        });
    }

    private void InterromperRespostaPendente()
    {
        TaskCompletionSource<string> tarefa;

        lock (travaResposta)
        {
            tarefa=respostaPendente;
            respostaPendente=null;
        }

        tarefa?.TrySetException(new Exception("Servidor Python encerrou comunicação."));
    }

    public async Task<DDAResultados> EnviarDados(DDADados dados)
    {
        if(!DDAPronto || processoPython==null || processoPython.HasExited)
        {
            UnityEngine.Debug.LogError("Servidor Python indisponível");
            return null;
        }

        TaskCompletionSource<string> tarefa=
            new TaskCompletionSource<string>(
                TaskCreationOptions.RunContinuationsAsynchronously
            );

        lock (travaResposta)
        {
            if (respostaPendente != null)
            {
                UnityEngine.Debug.LogError("Já eiste solicitação DDA aguardando resposta.");

                return null;
            }

            respostaPendente=tarefa;
        }

        try
        {
            string json=JsonUtility.ToJson(dados);

            processoPython.StandardInput.WriteLine(json);
            processoPython.StandardInput.Flush();

            string resposta=await tarefa.Task;

            DDAResultados resultado=JsonUtility.FromJson<DDAResultados>(resposta);

            return resultado; 
        }
        catch(Exception erro)
        {
            lock (travaResposta)
            {
                if(respostaPendente==tarefa)
                    respostaPendente=null;
            }

            UnityEngine.Debug.LogError(
                "Erro na comunicação com Python: " + erro.Message
            );

            return null;
        }
    }

    public void EncerrarPython()
    {

        if (processoPython == null)
        return;

        DDAPronto=false;
        DDAligado=false;
        InterromperRespostaPendente();

        DDAController.Instance.EncerrarDDA();

        UnityEngine.Debug.Log("Encerrando...");

        try
        {
            if (!processoPython.HasExited)
            {
                // Solicita que o Python encerre normalmente.
                processoPython.StandardInput.Close();

                // Aguarda até 1 segundo pelo encerramento.
                if (!processoPython.WaitForExit(1000))
                {
                    // Força o encerramento caso não responda.
                    processoPython.Kill();
                }
            }
        }
        catch (Exception erro)
        {
            UnityEngine.Debug.LogWarning(
                "Erro ao encerrar Python: " + erro.Message
            );
        }
        finally
        {
            processoPython.Dispose();
            processoPython = null;
        }
    }

    private void OnApplicationQuit()
    {
        EncerrarPython();
    }

    private void OnDestroy()
    {
        EncerrarPython();
    }
}
