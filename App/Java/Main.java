import java.awt.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.Base64;
import javax.swing.*;

public class Main {
    private static String usuarioId;
    private static String usuarioNome;
    private static JFrame janela;
    private static JLabel saudacao;
    private static JLabel saldoLabel;
    private static CardLayout cards;
    private static JPanel painelPrincipal;

    private static class Resultado {
        boolean ok;
        String mensagem;
        String id;
        String nome;
        long saldoCentavos;

        Resultado(boolean ok, String mensagem, String id, String nome, long saldo) {
            this.ok = ok;
            this.mensagem = mensagem;
            this.id = id;
            this.nome = nome;
            this.saldoCentavos = saldo;
        }
    }

    private static String escaparJson(String valor) {
        if (valor == null) return "";
        return valor.replace("\\", "\\\\")
                    .replace("\"", "\\\"")
                    .replace("\n", "\\n")
                    .replace("\r", "\\r")
                    .replace("\t", "\\t");
    }

    private static Path localizarProjeto() throws Exception {
        Path local = Paths.get(
            Main.class.getProtectionDomain().getCodeSource().getLocation().toURI()
        ).toAbsolutePath();

        if (Files.isRegularFile(local)) {
            local = local.getParent();
        }

        if (local.getFileName() != null &&
            local.getFileName().toString().equalsIgnoreCase("Java")) {
            local = local.getParent(); // App
        }

        Path projeto = local.getParent();
        Path script = projeto.resolve("App").resolve("Python").resolve("Src.py");
        if (!Files.exists(script)) {
            throw new FileNotFoundException(
                "Nao encontrei App/Python/Src.py em: " + script
            );
        }
        return script;
    }

    private static Resultado chamarPython(String requisicao) {
        try {
            Path script = localizarProjeto();
            Path projeto = script.getParent().getParent().getParent();
            boolean windows = System.getProperty("os.name").toLowerCase().contains("win");
            Path pythonVenv = windows
                ? projeto.resolve("Sistema").resolve("ambiente").resolve("Scripts").resolve("python.exe")
                : projeto.resolve("Sistema").resolve("ambiente").resolve("bin").resolve("python");

            String python;
            if (Files.exists(pythonVenv)) {
                python = pythonVenv.toString();
            } else {
                python = windows ? "python" : "python3";
            }

            ProcessBuilder construtor = new ProcessBuilder(
                python, script.toString()
            );
            construtor.directory(projeto.toFile());
            Process processo = construtor.start();

            try (BufferedWriter entrada = new BufferedWriter(
                    new OutputStreamWriter(
                        processo.getOutputStream(), StandardCharsets.UTF_8))) {
                entrada.write(requisicao);
                entrada.newLine();
            }

            String saida;
            try (BufferedReader leitor = new BufferedReader(
                    new InputStreamReader(
                        processo.getInputStream(), StandardCharsets.UTF_8))) {
                StringBuilder texto = new StringBuilder();
                String linha;
                while ((linha = leitor.readLine()) != null) {
                    if (texto.length() > 0) texto.append("\n");
                    texto.append(linha);
                }
                saida = texto.toString();
            }

            if (!processo.waitFor(30, java.util.concurrent.TimeUnit.SECONDS)) {
                processo.destroyForcibly();
                return new Resultado(false, "O Python demorou demais para responder.", "", "", 0);
            }

            String[] partes = saida.split("\\R", -1);
            if (partes.length < 5) {
                return new Resultado(false,
                    "Resposta inesperada do Python. Verifique Python e as bibliotecas instaladas.\n" + saida,
                    "", "", 0);
            }

            boolean ok = partes[0].equals("OK");
            String mensagem = decodificar(partes[1]);
            String id = decodificar(partes[2]);
            String nome = decodificar(partes[3]);
            long saldo = partes[4].isBlank() ? 0 : Long.parseLong(partes[4]);

            return new Resultado(ok, mensagem, id, nome, saldo);

        } catch (Exception erro) {
            return new Resultado(false,
                "Nao foi possivel iniciar o Python: " + erro.getMessage(),
                "", "", 0);
        }
    }

    private static String decodificar(String texto) {
        try {
            return new String(Base64.getDecoder().decode(texto), StandardCharsets.UTF_8);
        } catch (Exception erro) {
            return "";
        }
    }

    private static String requisicao(String acao, String nome, String senha,
                                     String id, String destinatario, String valor) {
        return "{"
            + "\"acao\":\"" + escaparJson(acao) + "\","
            + "\"nome\":\"" + escaparJson(nome) + "\","
            + "\"senha\":\"" + escaparJson(senha) + "\","
            + "\"usuario_id\":\"" + escaparJson(id) + "\","
            + "\"destinatario\":\"" + escaparJson(destinatario) + "\","
            + "\"valor\":\"" + escaparJson(valor) + "\""
            + "}";
    }

    private static String dinheiro(long centavos) {
        return String.format("R$ %d,%02d", centavos / 100, Math.abs(centavos % 100));
    }

    private static void mostrarMensagem(String mensagem, int tipo) {
        JOptionPane.showMessageDialog(janela, mensagem, "bankDEV", tipo);
    }

    private static JTextField campo(String dica) {
        JTextField campo = new JTextField();
        campo.setMaximumSize(new Dimension(340, 38));
        campo.setFont(new Font("SansSerif", Font.PLAIN, 15));
        campo.setToolTipText(dica);
        return campo;
    }

    private static JPasswordField campoSenha() {
        JPasswordField campo = new JPasswordField();
        campo.setMaximumSize(new Dimension(340, 38));
        campo.setFont(new Font("SansSerif", Font.PLAIN, 15));
        return campo;
    }

    private static JButton botao(String texto) {
        JButton botao = new JButton(texto);
        botao.setAlignmentX(Component.CENTER_ALIGNMENT);
        botao.setMaximumSize(new Dimension(340, 42));
        botao.setFont(new Font("SansSerif", Font.BOLD, 14));
        return botao;
    }

    private static JPanel formulario(String titulo) {
        JPanel painel = new JPanel();
        painel.setLayout(new BoxLayout(painel, BoxLayout.Y_AXIS));
        painel.setBorder(BorderFactory.createEmptyBorder(35, 65, 35, 65));
        painel.setBackground(Color.WHITE);

        JLabel cabecalho = new JLabel(titulo);
        cabecalho.setFont(new Font("SansSerif", Font.BOLD, 27));
        cabecalho.setAlignmentX(Component.CENTER_ALIGNMENT);
        painel.add(cabecalho);
        painel.add(Box.createVerticalStrut(28));
        return painel;
    }

    private static void atualizarSaldo() {
        Resultado r = chamarPython(
            requisicao("saldo", "", "", usuarioId, "", "")
        );
        if (r.ok) {
            saldoLabel.setText(dinheiro(r.saldoCentavos));
        } else {
            mostrarMensagem(r.mensagem, JOptionPane.ERROR_MESSAGE);
        }
    }

    private static void abrirPainel() {
        saudacao.setText("Ola, " + usuarioNome + "!");
        atualizarSaldo();
        cards.show(painelPrincipal, "painel");
    }

    private static void criarInterface() {
        janela = new JFrame("bankDEV");
        janela.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        janela.setSize(520, 570);
        janela.setMinimumSize(new Dimension(480, 520));
        janela.setLocationRelativeTo(null);

        cards = new CardLayout();
        painelPrincipal = new JPanel(cards);
        painelPrincipal.add(criarLogin(), "login");
        painelPrincipal.add(criarCadastro(), "cadastro");
        painelPrincipal.add(criarPainelConta(), "painel");

        janela.setContentPane(painelPrincipal);
        cards.show(painelPrincipal, "login");
        janela.setVisible(true);
    }

    private static JPanel criarLogin() {
        JPanel painel = formulario("bankDEV");
        JLabel subtitulo = new JLabel("Entre na sua conta");
        subtitulo.setAlignmentX(Component.CENTER_ALIGNMENT);
        painel.add(subtitulo);
        painel.add(Box.createVerticalStrut(24));

        JTextField nome = campo("Nome de usuario");
        JPasswordField senha = campoSenha();

        painel.add(new JLabel("Usuario"));
        painel.add(nome);
        painel.add(Box.createVerticalStrut(14));
        painel.add(new JLabel("Senha"));
        painel.add(senha);
        painel.add(Box.createVerticalStrut(24));

        JButton entrar = botao("Entrar");
        JButton cadastrar = botao("Criar conta");
        painel.add(entrar);
        painel.add(Box.createVerticalStrut(10));
        painel.add(cadastrar);

        entrar.addActionListener(e -> {
            String senhaTexto = new String(senha.getPassword());
            Resultado r = chamarPython(
                requisicao("login", nome.getText(), senhaTexto, "", "", "")
            );
            java.util.Arrays.fill(senha.getPassword(), '\0');

            if (r.ok) {
                usuarioId = r.id;
                usuarioNome = r.nome;
                abrirPainel();
            } else {
                mostrarMensagem(r.mensagem, JOptionPane.ERROR_MESSAGE);
            }
        });

        cadastrar.addActionListener(e -> {
            cards.show(painelPrincipal, "cadastro");
        });

        return painel;
    }

    private static JPanel criarCadastro() {
        JPanel painel = formulario("Criar conta");
        painel.add(new JLabel("Escolha um nome de usuario"));
        JTextField nome = campo("Nome de usuario");
        painel.add(nome);
        painel.add(Box.createVerticalStrut(14));

        painel.add(new JLabel("Crie uma senha (minimo 8 caracteres)"));
        JPasswordField senha = campoSenha();
        painel.add(senha);
        painel.add(Box.createVerticalStrut(24));

        JButton criar = botao("Cadastrar");
        JButton voltar = botao("Voltar");
        painel.add(criar);
        painel.add(Box.createVerticalStrut(10));
        painel.add(voltar);

        criar.addActionListener(e -> {
            String senhaTexto = new String(senha.getPassword());
            Resultado r = chamarPython(
                requisicao("cadastrar", nome.getText(), senhaTexto, "", "", "")
            );
            java.util.Arrays.fill(senha.getPassword(), '\0');

            if (r.ok) {
                mostrarMensagem(r.mensagem, JOptionPane.INFORMATION_MESSAGE);
                cards.show(painelPrincipal, "login");
            } else {
                mostrarMensagem(r.mensagem, JOptionPane.ERROR_MESSAGE);
            }
        });

        voltar.addActionListener(e -> cards.show(painelPrincipal, "login"));
        return painel;
    }

    private static JPanel criarPainelConta() {
        // Tela principal: somente a apresentação visual foi modernizada.
        JPanel painel = new JPanel(new BorderLayout(0, 18));
        painel.setBackground(new Color(12, 20, 36));
        painel.setBorder(BorderFactory.createEmptyBorder(24, 26, 20, 26));

        // Cabeçalho
        JPanel cabecalho = new JPanel(new BorderLayout());
        cabecalho.setOpaque(false);

        JPanel marca = new JPanel();
        marca.setOpaque(false);
        marca.setLayout(new BoxLayout(marca, BoxLayout.Y_AXIS));

        JLabel logo = new JLabel("bankDEV");
        logo.setForeground(new Color(244, 247, 255));
        logo.setFont(new Font("SansSerif", Font.BOLD, 25));

        JLabel descricao = new JLabel("PAINEL DA CONTA");
        descricao.setForeground(new Color(139, 158, 188));
        descricao.setFont(new Font("SansSerif", Font.BOLD, 10));

        marca.add(logo);
        marca.add(Box.createVerticalStrut(3));
        marca.add(descricao);

        saudacao = new JLabel("Olá!");
        saudacao.setForeground(new Color(205, 216, 235));
        saudacao.setFont(new Font("SansSerif", Font.PLAIN, 13));
        saudacao.setHorizontalAlignment(SwingConstants.RIGHT);

        cabecalho.add(marca, BorderLayout.WEST);
        cabecalho.add(saudacao, BorderLayout.EAST);
        painel.add(cabecalho, BorderLayout.NORTH);

        // Cartão de saldo
        JPanel centro = new JPanel();
        centro.setOpaque(false);
        centro.setLayout(new BoxLayout(centro, BoxLayout.Y_AXIS));

        JPanel cartaoSaldo = new JPanel();
        cartaoSaldo.setBackground(new Color(32, 91, 166));
        cartaoSaldo.setLayout(new BoxLayout(cartaoSaldo, BoxLayout.Y_AXIS));
        cartaoSaldo.setBorder(BorderFactory.createCompoundBorder(
            BorderFactory.createLineBorder(new Color(65, 125, 204), 1),
            BorderFactory.createEmptyBorder(20, 22, 20, 22)
        ));
        cartaoSaldo.setAlignmentX(Component.LEFT_ALIGNMENT);
        cartaoSaldo.setMaximumSize(new Dimension(Integer.MAX_VALUE, 145));

        JLabel legenda = new JLabel("SALDO DISPONÍVEL");
        legenda.setForeground(new Color(211, 228, 250));
        legenda.setFont(new Font("SansSerif", Font.BOLD, 11));

        saldoLabel = new JLabel("R$ 0,00");
        saldoLabel.setForeground(Color.WHITE);
        saldoLabel.setFont(new Font("SansSerif", Font.BOLD, 32));

        JLabel aviso = new JLabel("Saldo da sua conta de demonstração");
        aviso.setForeground(new Color(211, 228, 250));
        aviso.setFont(new Font("SansSerif", Font.PLAIN, 11));

        cartaoSaldo.add(legenda);
        cartaoSaldo.add(Box.createVerticalStrut(9));
        cartaoSaldo.add(saldoLabel);
        cartaoSaldo.add(Box.createVerticalStrut(5));
        cartaoSaldo.add(aviso);

        JLabel tituloAcoes = new JLabel("AÇÕES RÁPIDAS");
        tituloAcoes.setForeground(new Color(226, 234, 247));
        tituloAcoes.setFont(new Font("SansSerif", Font.BOLD, 11));
        tituloAcoes.setAlignmentX(Component.LEFT_ALIGNMENT);

        centro.add(cartaoSaldo);
        centro.add(Box.createVerticalStrut(22));
        centro.add(tituloAcoes);
        centro.add(Box.createVerticalStrut(10));

        JPanel acoes = new JPanel(new GridLayout(2, 2, 10, 10));
        acoes.setOpaque(false);
        acoes.setAlignmentX(Component.LEFT_ALIGNMENT);

        JButton pix = new JButton("PIX");
        JButton deposito = new JButton("Depositar");
        JButton saque = new JButton("Sacar");
        JButton atualizar = new JButton("Atualizar saldo");

        JButton[] botoes = {pix, deposito, saque, atualizar};
        Color[] fundos = {
            new Color(31, 112, 196),
            new Color(28, 125, 104),
            new Color(150, 75, 83),
            new Color(42, 57, 80)
        };

        for (int i = 0; i < botoes.length; i++) {
            JButton botao = botoes[i];
            botao.setFont(new Font("SansSerif", Font.BOLD, 13));
            botao.setForeground(Color.WHITE);
            botao.setBackground(fundos[i]);
            botao.setOpaque(true);
            botao.setBorder(BorderFactory.createCompoundBorder(
                BorderFactory.createLineBorder(new Color(255, 255, 255, 25)),
                BorderFactory.createEmptyBorder(13, 8, 13, 8)
            ));
            botao.setFocusPainted(false);
            botao.setCursor(new Cursor(Cursor.HAND_CURSOR));
            acoes.add(botao);
        }

        centro.add(acoes);
        painel.add(centro, BorderLayout.CENTER);

        // Rodapé
        JPanel rodape = new JPanel(new BorderLayout());
        rodape.setOpaque(false);

        JLabel nota = new JLabel("Ambiente de simulação");
        nota.setForeground(new Color(119, 139, 168));
        nota.setFont(new Font("SansSerif", Font.PLAIN, 10));

        JButton sair = new JButton("Sair da conta");
        sair.setForeground(new Color(224, 232, 245));
        sair.setBackground(new Color(28, 39, 58));
        sair.setFont(new Font("SansSerif", Font.BOLD, 11));
        sair.setBorder(BorderFactory.createEmptyBorder(8, 13, 8, 13));
        sair.setFocusPainted(false);
        sair.setCursor(new Cursor(Cursor.HAND_CURSOR));

        rodape.add(nota, BorderLayout.WEST);
        rodape.add(sair, BorderLayout.EAST);
        painel.add(rodape, BorderLayout.SOUTH);

        // Mantém as mesmas operações e chamadas ao Python.
        pix.addActionListener(e -> realizarPix());
        deposito.addActionListener(e -> realizarDeposito());
        saque.addActionListener(e -> realizarSaque());
        atualizar.addActionListener(e -> atualizarSaldo());
        sair.addActionListener(e -> {
            usuarioId = null;
            usuarioNome = null;
            cards.show(painelPrincipal, "login");
        });

        return painel;
    }

    private static void realizarPix() {
        JTextField destinatario = new JTextField();
        JTextField valor = new JTextField();

        JPanel formulario = new JPanel(new GridLayout(0, 1, 5, 5));
        formulario.add(new JLabel("Nome do usuario que vai receber:"));
        formulario.add(destinatario);
        formulario.add(new JLabel("Valor (ex.: 25,50):"));
        formulario.add(valor);
        formulario.add(new JLabel("Isto e uma transferencia ficticia do bankDEV."));

        int escolha = JOptionPane.showConfirmDialog(
            janela, formulario, "PIX simulado",
            JOptionPane.OK_CANCEL_OPTION, JOptionPane.PLAIN_MESSAGE
        );

        if (escolha != JOptionPane.OK_OPTION) return;

        Resultado r = chamarPython(
            requisicao("pix", "", "", usuarioId,
                       destinatario.getText(), valor.getText())
        );

        mostrarMensagem(
            r.mensagem,
            r.ok ? JOptionPane.INFORMATION_MESSAGE : JOptionPane.ERROR_MESSAGE
        );
        if (r.ok) saldoLabel.setText(dinheiro(r.saldoCentavos));
    }

    private static void realizarDeposito() {
        String valor = JOptionPane.showInputDialog(
            janela, "Valor para deposito ficticio (ex.: 100,00):"
        );
        if (valor == null || valor.isBlank()) return;

        Resultado r = chamarPython(
            requisicao("depositar", "", "", usuarioId, "", valor)
        );

        mostrarMensagem(
            r.mensagem,
            r.ok ? JOptionPane.INFORMATION_MESSAGE : JOptionPane.ERROR_MESSAGE
        );
        if (r.ok) saldoLabel.setText(dinheiro(r.saldoCentavos));
    }

    private static void realizarSaque() {
        String valor = JOptionPane.showInputDialog(
            janela, "Valor para saque ficticio (ex.: 25,00):"
        );
        if (valor == null || valor.isBlank()) return;

        Resultado r = chamarPython(
            requisicao("sacar", "", "", usuarioId, "", valor)
        );

        mostrarMensagem(
            r.mensagem,
            r.ok ? JOptionPane.INFORMATION_MESSAGE : JOptionPane.ERROR_MESSAGE
        );
        if (r.ok) saldoLabel.setText(dinheiro(r.saldoCentavos));
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(Main::criarInterface);
    }
}
