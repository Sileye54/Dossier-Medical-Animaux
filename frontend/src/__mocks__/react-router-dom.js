const React = require("react");

const navigateMock = jest.fn();

module.exports = {
  MemoryRouter: ({ children }) => React.createElement("div", null, children),
  useNavigate: () => navigateMock,
  useParams: () => ({}),
  useLocation: () => ({ pathname: "/" }),
  Link: ({ children, ...props }) => React.createElement("a", props, children),
};
