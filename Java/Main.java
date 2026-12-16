import java.util.*;
import javax.swing.*;
import java.awt.*;

public class Main {
    static HashMap<String, String> banco = new HashMap<>();


    public static void print(String txt) {
        System.out.println(txt);
    }

    public static void janela_pix(JFrame janelaalt){
        JFrame janela = new JFrame();
        janela.setSize(500,500);
        janela.setLocationRelativeTo(null);
        janela.setDefaultCloseOperation(JFrame.DISPOSE_ON_CLOSE);
        janela.setLayout(null);
        janela.setTitle("Banco - PIX");
        janela.setResizable(false);

        JLabel titulo = new JLabel("PIX");
        JLabel user = new JLabel("User:");
        JLabel senha = new JLabel("Sua senha:");
        JLabel resposta = new JLabel("");

        JButton enter = new JButton("Enter");
        JButton sair = new JButton("Sair");

        JTextField cm_login = new JTextField();
        JPasswordField cm_password = new JPasswordField();
        TextField quantidade = new TextField();

        titulo.setBounds(225, 40, 50, 30);
        user.setBounds(80, 110, 80, 25);
        cm_login.setBounds(170, 110, 220, 25);
        senha.setBounds(80, 155, 80, 25);
        cm_password.setBounds(170, 155, 220, 25);
        quantidade.setBounds(170, 200, 220, 25);
        enter.setBounds(122, 260, 110, 35);
        sair.setBounds(252, 260, 110, 35);
        resposta.setBounds(80, 320, 310, 25);

        janela.add(titulo);
        janela.add(user);
        janela.add(senha);
        janela.add(cm_login);
        janela.add(cm_password);
        janela.add(quantidade);
        janela.add(enter);
        janela.add(sair);
        janela.add(resposta);

        janela.setVisible(true);


    }

    public static void janela_principal(JFrame janelaALT) {
        String nome = banco.keySet().toString();

        JFrame janela_pr = new JFrame();

        janela_pr.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        janela_pr.setTitle("Banco - Conta");
        janela_pr.setResizable(false);
        janela_pr.setLocationRelativeTo(null);
        janela_pr.setLayout(null);
        janela_pr.setSize(800,600);

        JLabel titulo = new JLabel("Seja bem-vindo " + nome);
        JLabel saldo = new JLabel();

        JButton b_pix = new JButton("PIX");
        JButton b_sair = new JButton("Sair");

        titulo.setBounds(150, 60, 500, 40);
        saldo.setBounds(150, 120, 500, 30);
        b_pix.setBounds(250, 200, 300, 40);
        b_sair.setBounds(250, 255, 300, 40);

        titulo.setHorizontalAlignment(SwingConstants.CENTER);
        saldo.setHorizontalAlignment(SwingConstants.CENTER);

        titulo.setFont(new Font("SansSerif", Font.BOLD, 28));
        saldo.setFont(new Font("SansSerif", Font.PLAIN, 22));

        janela_pr.add(titulo);
        janela_pr.add(saldo);
        janela_pr.add(b_pix);
        janela_pr.add(b_sair);

        b_sair.addActionListener(e -> {
            System.exit(0);
        });
        b_pix.addActionListener(e -> {
            janela_pix(null);
        });

        janela_pr.setVisible(true);
        janelaALT.setVisible(false);
    }

    public static void janela_termos(JFrame janelaALT) {

        String termos = """
        bankDEV
        TERMOS DE USO

        1. ACEITAÇÃO
        Ao criar uma conta, o usuário concorda
        com os termos de uso do BankDEV.

        2. CADASTRO
        O usuário deverá fornecer um login e
        uma senha válidos.

        3. SEGURANÇA
        O usuário é responsável por manter
        sua senha em segurança.

        4. USO DA PLATAFORMA
        É proibido acessar contas de terceiros
        ou utilizar o sistema indevidamente.

        5. PRIVACIDADE
        Os dados cadastrados serão utilizados
        exclusivamente pelo sistema fictício.

        6. SUSPENSÃO
        Contas que violem os termos poderão
        ser suspensas pelo administrador.

        7. DISPOSIÇÕES FINAIS
        O uso do RadaBank implica na aceitação
        destes termos.

        Desenvolvido por Rada.
        """;

        JFrame janela_termos = new JFrame();
        janela_termos.setLayout(null);
        janela_termos.setTitle("Banco - Termos de uso");
        janela_termos.setSize(400, 400);
        janela_termos.setLocationRelativeTo(null);
        janela_termos.setDefaultCloseOperation(JFrame.DISPOSE_ON_CLOSE);
        janela_termos.setResizable(false);

        JTextArea area = new JTextArea(termos);
        area.setEditable(false);
        area.setLineWrap(true);
        area.setWrapStyleWord(true);

        JScrollPane scroll = new JScrollPane(area);
        scroll.setPreferredSize(new java.awt.Dimension(350, 300));

        janela_termos.add(scroll);

        JButton b_voltar = new JButton("Voltar");


        scroll.setBounds(20, 20, 345, 280);
        b_voltar.setBounds(20, 310, 345, 34);

        janela_termos.add(b_voltar);

        b_voltar.addActionListener(e -> {
            janela_termos.dispose();
            janelaALT.setVisible(true);
        });

        janela_termos.setVisible(true);



    }

    public static void janela_criar(JFrame janelaALT) {






        JFrame Janela_login = new JFrame();
        Janela_login.setDefaultCloseOperation(JFrame.DISPOSE_ON_CLOSE);
        Janela_login.setTitle("Banco - Login");
        Janela_login.setResizable(false);
        Janela_login.setLocationRelativeTo(null);
        Janela_login.setLayout(null);
        Janela_login.setSize(400,350);

        JLabel t_titulo = new JLabel("Crie Sua Conta!");
        JLabel t_titulo2 = new JLabel("Login:");
        JLabel t_titulo3 = new JLabel("Senha:");
        JButton b_cadastrar = new JButton("Cadastrar Conta");
        JButton b_voltar = new JButton("Voltar");

        JPasswordField pf_senha = new JPasswordField();
        JTextField pf_login = new JTextField();

        Janela_login.add(t_titulo);
        Janela_login.add(t_titulo2);
        Janela_login.add(t_titulo3);
        Janela_login.add(pf_senha);
        Janela_login.add(pf_login);
        Janela_login.add(b_cadastrar);
        Janela_login.add(b_voltar);

        b_cadastrar.addActionListener(e -> {
            String senha = new String(pf_senha.getPassword());
            String login = pf_login.getText();

            if (login.isEmpty()) {
                JOptionPane.showMessageDialog(null, "Digite seu senha!");

            } else if (senha.isEmpty()) {
                JOptionPane.showMessageDialog(null, "Digite seu login!");

            } else {
                banco.put(login, senha);
                JOptionPane.showMessageDialog(null, "Conta criada com sucesso!");

            }

        });

        b_voltar.addActionListener(e -> {
            Janela_login.dispose();
            janelaALT.setVisible(true);
        });


        t_titulo.setBounds(40, 20, 300, 30);
        b_voltar.setBounds(40, 259, 300, 34);
        t_titulo2.setBounds(40, 70, 300, 20);
        pf_login.setBounds(40, 92, 300, 30);
        t_titulo3.setBounds(40, 132, 300, 20);
        pf_senha.setBounds(40, 154, 300, 30);
        b_cadastrar.setBounds(40, 200, 300, 34);

        t_titulo.setHorizontalAlignment(SwingConstants.CENTER);


        janelaALT.setVisible(false);
        Janela_login.setVisible(true);

    }
    public static void main(String[] args) {



        String dev = "By Rada";

        JFrame janela = new JFrame();
        janela.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        janela.setSize(400,460);
        janela.setResizable(false);
        janela.setLocationRelativeTo(null);
        janela.setLayout(null);
        janela.setTitle("Login - Banco");

        JLabel Titulo = new JLabel("Seja bem-vindo!");
        JLabel Sobretitulo = new JLabel("Para continuar digite seu Login!");
        JLabel t_senha = new JLabel("Senha:");
        JLabel t_login = new JLabel("Login:");
        JLabel serv_resposta = new JLabel();


        JPasswordField Senha_digitada = new JPasswordField();
        JTextField User_digitada = new JTextField();

        JButton b_login = new JButton("Login");
        JButton b_sair = new JButton("Sair");
        JButton b_criar = new JButton("Não tenho uma conta!");
        JButton b_termos = new JButton("Termos de uso");


        janela.add(Titulo);
        janela.add(Sobretitulo);
        janela.add(t_login);
        janela.add(User_digitada);
        janela.add(t_senha);
        janela.add(Senha_digitada);
        janela.add(b_login);
        janela.add(b_criar);
        janela.add(b_termos);
        janela.add(b_sair);
        janela.add(serv_resposta);

        b_sair.addActionListener(e -> {
            System.exit(0);
        });

        b_login.addActionListener(e -> {
            String User_digitadaRES = User_digitada.getText();
            String Senha_digitadaRES = Senha_digitada.getText();
            if (User_digitadaRES.isEmpty()) {
                serv_resposta.setText("Digite seu Login!");
            } else if (Senha_digitadaRES.isEmpty()) {
                serv_resposta.setText("Digite seu Senha!");

            } else if (banco.containsKey(User_digitadaRES) && banco.get(User_digitadaRES).equals(Senha_digitadaRES)) {
                serv_resposta.setText("Seja bem-vindo!");
                janela_principal(janela);
            } else {
                serv_resposta.setText("Conta não encontrada!");
            }
        });

        b_criar.addActionListener(e -> {
            janela_criar(janela);
        });

        b_termos.addActionListener(e -> {
            janela_termos(janela);
        });


        Titulo.setHorizontalAlignment(SwingConstants.CENTER);
        Sobretitulo.setHorizontalAlignment(SwingConstants.CENTER);
        serv_resposta.setHorizontalAlignment(SwingConstants.CENTER);

        Titulo.setBounds(40, 20, 300, 30);
        Sobretitulo.setBounds(40, 55, 300, 20);
        t_login.setBounds(40, 95, 300, 20);
        User_digitada.setBounds(40, 117, 300, 30);
        t_senha.setBounds(40, 157, 300, 20);
        Senha_digitada.setBounds(40, 179, 300, 30);
        serv_resposta.setBounds(40, 215, 300, 20);
        b_login.setBounds(40, 245, 300, 34);
        b_criar.setBounds(40, 289, 300, 34);
        b_termos.setBounds(40, 333, 300, 34);
        b_sair.setBounds(40, 377, 300, 34);

        janela.setVisible(true);
    }
}
