using System;
using System.Data.Common;
using System.Diagnostics;
using System.Dynamic;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;

public class DDAConnector : MonoBehaviour
{
    private Process processoPython;

    [Header("Config")]
    [SerializeField] private string executavelPython="python";

    private string caminhoScript;

    public bool DDAPronto {get; private set; }=false;

    private void Awake()
    {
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
            }
        }
        catch(Exception erro){
                UnityEngine.Debug.LogError(
                "Erro ao verificar inicialização do DDA: " + erro.Message
            );
        }
    }

    private void EncerrarPython()
    {

        if (processoPython == null)
        return;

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

    private void OnAplicationQuit()
    {
        EncerrarPython();
    }

    private void OnDestroy()
    {
        EncerrarPython();
    }
}
